"""Black-box checks for reception, transfer and the writing trial handoff."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FICTION = Path(__file__).resolve().parent / "fiction"
SEED = FICTION / "learning" / "wuxia"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Learning(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / "run"
        self.library = SEED / "works.json"
        self.pred = SEED / "first" / "forecast.json"
        self.reviews = SEED / "first" / "reviews.json"

    def file(self, name, data):
        path = self.base / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def cli(self, *args, error=None, tool="learn.py"):
        result = subprocess.run([sys.executable, "-I", "-X", "utf8", "-B",
                                 FICTION / tool, *args], cwd=self.base,
                                encoding="utf-8", capture_output=True)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def start(self):
        self.cli("prepare", self.library, self.root)

    def lock(self, path=None, **kwargs):
        self.cli("lock", self.root, path or self.pred, "--exposure", "replay", **kwargs)

    def test_split_and_first_record(self):
        self.start()
        public = read(self.root / "prompt.json")
        self.assertEqual([c["id"] for c in public["cards"]], ["w04", "w05"])
        self.assertEqual(set(public["cards"][0]), {"brief", "id"})
        self.cli("reveal", self.root, self.reviews, error="locked.json")
        self.lock()
        self.lock(error="locked.json")
        self.cli("reveal", self.root, self.reviews)
        self.cli("reveal", self.root, self.reviews, error="report.json")
        out = self.cli("verify", self.root, self.reviews)
        self.assertIn("w04 character opposed", out)
        self.assertIn("w04 craft unknown", out)
        self.assertIn("w05 premise aligned", out)
        self.assertIn("w05 pace unknown", out)
        self.assertIn("Unpredicted observations: 5", out)

    def test_reject_malformed_and_partial_data(self):
        catalog = read(self.library)
        catalog[-1]["title"] = " 무당 마검 "
        self.cli("prepare", self.file("dup", catalog), self.root, error="Duplicate work")
        self.start()
        p = read(self.pred)
        self.lock(self.file("empty", []), error="nonempty")
        self.lock(self.file("part", p[:1]), error="exactly")
        self.lock(self.file("repeat", p + p), error="Duplicate prediction")
        p[0]["axis"] = "stars"
        self.lock(self.file("bad", p), error="Invalid label")
        self.lock()
        r = read(self.reviews)
        for invalid, error in ((r[:1], "Missing work"), (r + r, "Repeated evidence"),
                               (read(SEED / "study.json"), "Unassigned work"),
                               ([dict(r[0], url="")], "Missing url")):
            self.cli("reveal", self.root, self.file("bad", invalid), error=error)
        self.assertFalse((self.root / "report.json").exists())

    def test_exposed_study_and_conflict(self):
        self.cli("prepare", self.library, self.root, "--split", "study")
        p = self.file("p", [dict(id=i, axis=axis, polarity="positive", reason="연습",
                                 alternative="반례") for i, axis in
                            [("w01", "entry"), ("w02", "world"), ("w03", "dialogue")]])
        self.cli("lock", self.root, p, "--exposure", "masked", error="exposed")
        self.lock(p)
        self.cli("reveal", self.root, SEED / "study.json")
        self.assertIn("w01 entry opposed", self.cli("verify", self.root, SEED / "study.json"))
        for folder in ("first", "next"):
            path = SEED / folder
            self.assertEqual(read(path / "forecast.json"), read(path / "run/locked.json")["predictions"])
            out = self.cli("verify", path / "run", path / "reviews.json")
        self.assertIn("w06 combat mixed", out)
        self.assertIn("w06 character unknown", out)

    def test_source_binding_and_trial(self):
        self.start()
        self.lock()
        reviews = self.file("reviews.json", read(self.reviews))
        self.cli("reveal", self.root, reviews)
        lesson = read(SEED / "first/lesson.json")
        fresh = SEED / "next/works.json"
        def transfer(works, **kwargs):
            self.cli("prepare", works, self.base / "new", "--lesson",
                     self.file("lesson.json", lesson), **kwargs)
        transfer(self.library, error="Duplicate work")
        lesson["source"] = "w04/craft"
        transfer(fresh, error="needs observed")
        lesson["source"] = "w04/character"
        transfer(fresh)
        self.assertEqual(read(self.base / "new/prompt.json")["lesson"]["change"], lesson["change"])
        trial = self.base / "paired"
        self.cli("prepare", self.base / "lesson.json", trial, tool="trial.py")
        prompts = [p.read_text(encoding="utf-8") for p in trial.glob("*/prompt.txt")]
        self.assertEqual(len(prompts), 4)
        self.assertEqual(sum(lesson["change"] in p for p in prompts), 2)

    def test_changed_inputs(self):
        self.start()
        prompt = read(self.root / "prompt.json")
        self.file("run/prompt.json", {})
        self.lock(error="Prompt changed")
        self.file("run/prompt.json", prompt)
        self.lock()
        self.cli("reveal", self.root, self.reviews)
        changed = read(self.reviews)
        changed[0]["note"] = "변경"
        self.cli("verify", self.root, self.file("r", changed), error="Evidence or report")
        lock = read(self.root / "locked.json")
        lock["predictions"][0]["reason"] = "변경"
        self.file("run/locked.json", lock)
        self.cli("verify", self.root, self.reviews, error="Evidence or report")
        data = read(self.root / "catalog.json")
        data["works"][0]["author"] = "다름"
        self.file("run/catalog.json", data)
        self.cli("verify", self.root, self.reviews, error="Registration changed")

    def test_continue_from_mixed_report_without_exposing_reviews(self):
        candidate = SEED / "next/lesson.json"
        old = SEED / "next/works.json"
        self.cli("prepare", old, self.root, "--lesson", candidate, error="Duplicate work")
        new = [dict(id="new", title="가상 시험 자료", author="시험", split="test",
                    url="https://example.org/test", brief="두 사람이 함께 싸우는 대목")]
        self.cli("prepare", self.file("new.json", new), self.root, "--lesson", candidate)
        prompt = read(self.root / "prompt.json")
        self.assertEqual(set(prompt["lesson"]), {"change", "protect", "exception"})
        self.assertEqual(prompt["lesson"]["change"], read(candidate)["change"])
        self.assertNotIn("w06", str(prompt))


if __name__ == "__main__":
    unittest.main()
