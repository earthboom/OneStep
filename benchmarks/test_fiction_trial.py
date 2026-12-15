"""Exercise the same offline commands as the benchmark operator."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent / "fiction" / "trial.py"


class Trial(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.root = self.work / "run"

    def cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, "-I", "-X", "utf8", "-B", TOOL, *args],
                           cwd=self.work, encoding="utf-8", capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout.strip()

    def setup_plan(self, fresh=True):
        plan = dict(common="공통", practice="첫 장면", transfer="다른 장면", change="시점 점검",
                    audience="독자", protect="말투", target="행동", budget="1회",
                    environment="fixture", fresh=fresh)
        (self.work / "plan").write_text(json.dumps(plan), encoding="utf-8")
        self.cli("prepare", "plan", self.root)
        jobs = json.loads((self.root / "private.json").read_text(encoding="utf-8"))["jobs"]
        for code, job in jobs.items():
            prompt = (self.root / code / "prompt.txt").read_text(encoding="utf-8")
            expected = "공통\n\n" + plan[job["task"]]
            if job["arm"] == "variant":
                expected += "\n\n시점 점검"
            self.assertEqual(prompt, expected)
        return list(jobs)

    def fill(self, codes, **overrides):
        for i, c in enumerate(codes):
            note = dict(stage="delivery", session=str(i), isolated=True,
                        forecast="숨김", deviation="")
            if i == 0:
                note.update(overrides)
            (self.work / "note").write_text(json.dumps(note), encoding="utf-8")
            (self.work / "text").write_bytes(f"원고 — {i}\r\n".encode())
            self.cli("capture", self.root, c, "text", "note")

    def test_mask_reverse_freeze(self):
        jobs = self.setup_plan()
        self.fill(jobs)
        self.cli("capture", self.root, jobs[0], "text", "note", ok=False)
        self.assertEqual(self.cli("pack", self.root), "awaiting-review")
        out = self.root / "pack"
        key = json.loads((out / "private.json").read_text(encoding="utf-8"))
        self.assertEqual(len(key["order1"]), 2)
        for label, pair in key["order1"].items():
            for i, code in enumerate(pair):
                expected = f"원고 — {jobs.index(code)}\r\n".encode()
                for order, pos in (("1", i + 1), ("2", 2 - i)):
                    self.assertEqual((out / label / order / f"{pos}.txt").read_bytes(), expected)
        self.cli("pack", self.root, ok=False)
        self.cli("prepare", "plan", self.root, ok=False)

    def test_coaching(self):
        self.fill(self.setup_plan(), stage="coached")
        self.assertEqual(self.cli("pack", self.root), "exploratory")

    def test_shared_session(self):
        self.fill(self.setup_plan(), session="1")
        self.assertEqual(self.cli("pack", self.root), "exploratory")

    def test_mixed_raw_and_delivery(self):
        self.fill(self.setup_plan(), stage="raw")
        self.assertEqual(self.cli("pack", self.root), "exploratory")

    def test_changed_prompt_rejected_before_registration(self):
        jobs = self.setup_plan()
        folder = self.root / jobs[0]
        (folder / "prompt.txt").write_bytes(b"changed")
        (self.work / "note").write_text('{"stage":"delivery","forecast":"test"}')
        (self.work / "text").write_bytes(b"prose")
        self.cli("capture", self.root, jobs[0], "text", "note", ok=False)
        self.assertFalse((folder / "original.txt").exists())

    def test_exposed(self):
        self.fill(self.setup_plan(False))
        self.assertEqual(self.cli("pack", self.root), "exploratory")

    def test_failure(self):
        self.fill(self.setup_plan(), stage="failed", deviation="timeout")
        self.assertEqual(self.cli("pack", self.root), "exploratory")
        self.assertFalse(list((self.root / "pack").rglob("*.txt")))

    def test_incomplete_or_changed(self):
        jobs = self.setup_plan()
        self.cli("pack", self.root, ok=False)
        self.fill(jobs)
        (self.root / jobs[2] / "original.txt").write_bytes(b"replacement")
        self.cli("pack", self.root, ok=False)
        self.assertFalse((self.root / "pack").exists())


if __name__ == "__main__":
    unittest.main()
