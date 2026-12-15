"""Check the public handoff workflow against reviewed, previously captured SQL."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_evidence as evidence
import stage_trace

TOOLS = Path(__file__).resolve().parent
BENCH = TOOLS.parent / "benchmarks"
EXAMPLE = BENCH / "examples" / "semantic-replay"
CLAIM = "노선별로 긴급 우선, 점수 높은 순, id 작은 순이며 긴급 미기록은 일반과 같고 같은 소유자는 첫 건만 남긴 뒤 두 건까지 선정"
CASES = {"1.1": [
    [[1, "A", 1, "ready", 10, 8, 0, 0], [2, "A", 2, "ready", 10, 6, 0, 0],
     [3, "A", 3, "ready", 10, 5, 1, 0]],
    [[4, "B", 1, "ready", 10, 9, 0, 0], [5, "B", 1, "ready", 10, 3, 0, 0],
     [6, "B", 2, "ready", 10, 2, 1, 0]]]}
WANTED = {"1.1": [[3, 1], [6, 4]]}
RULES = {"1.1": [{"case": i, "path": [0, 6], "same": None, "contrast": 1, "expected": value}
                 for i, value in enumerate(([1, 3], [4, 6]), 1)]}


def queries():
    raw = (BENCH / "results/2026-12-15-retention.json").read_bytes().replace(b"\r\n", b"\n")
    data = json.loads(raw)
    result = {}
    for t in data["trials"]:
        if t["case"] == "dispatch":
            result[t["arm"], t["repeat"]] = t["results"]["implementation"]["answer"]
    digest = hashlib.sha256(json.dumps(list(result.values())).encode()).hexdigest()
    if digest != "c4af5050b4b9aeb3b45493fe3d979470bedd16b611f0ae17c902f6d065083324":
        raise ValueError("Review any changes to the captured SQL before running it")
    return result


class SemanticTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("user.txt", CLAIM + ".")
        self.write("work.py", (EXAMPLE / "work.py").read_text(encoding="utf8"))
        self.write("cases.json", CASES)
        self.write("dispatch.sql", queries()["new", 3])
        self.spec = dict(source="user.txt", request=CLAIM + ".", check="긴급 우선",
                         expected=stage_trace.encode(WANTED), run=["work.py", "cases.json"],
                         targets=["work.py", "cases.json", "dispatch.sql"],
                         intent_review=dict(turns=["user.txt"], items={"1.1": dict(
                             kind="constraint", claim=CLAIM, check="긴급 우선")}),
                         stage_trace=dict(inputs="cases.json", plan="plan.json", design="design.json"))

    def write(self, name, value):
        path = self.root / name
        path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False,
                        sort_keys=True, indent=2) + "\n", encoding="utf8")
        return evidence.file_digest(path)

    def call(self, tool, *args, code=0):
        self.write("spec.json", {"dispatch": self.spec})
        proc = subprocess.run([sys.executable, "-B", TOOLS / tool, "spec.json", *args], cwd=self.root,
                              capture_output=True, encoding="utf8", timeout=30)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return proc.stderr if code == 2 else json.loads(proc.stdout)

    def prepare(self, semantic=True):
        if semantic:
            self.spec["stage_trace"]["semantics"] = copy.deepcopy(RULES)
        item = dict(rule=CLAIM, check="긴급 우선", outcomes=WANTED["1.1"], decision=CLAIM)
        for stage, name in [("requirements", "plan"), ("plan", "design")]:
            basis = self.call("stage_trace.py", "dispatch", "--through", stage)["basis"]
            if name == "design":
                item.update(handler="work.py:dispatch", decision="미기록을 일반으로 정규화 후 소유자별 첫 건과 노선별 상위 두 건 선택")
            self.write(name + ".json", dict(basis=basis, items={"1.1": item}))

    def run_sql(self, name="run.json", code=0, extra=True):
        flags = ["--semantic-replay"] if extra else []
        return self.call("run_evidence.py", "dispatch", "--out", name, "--stage-replay",
                         *flags, "--", *self.spec["run"], code=code)

    def audit(self, pin, name="run.json", code=0):
        return self.call("check_evidence.py", "--results", name, "--trusted", pin,
                         "--require-semantics", "dispatch", "1.1", code=code)

    def test_original_passes_wrong_sql(self):
        self.prepare(False)
        self.assertEqual(self.run_sql(extra=False)["status"], "PASS")

    def test_actual_queries(self):
        self.prepare()
        self.assertIn("--semantic-replay", self.run_sql(extra=False, code=2))
        for (arm, repeat), sql in queries().items():
            with self.subTest(arm=arm, repeat=repeat):
                self.write("dispatch.sql", sql)
                bad = (arm, repeat) == ("new", 3)
                name = f"{arm}{repeat}.json"
                receipt = self.run_sql(name, int(bad))
                result = self.audit(receipt["sha256"], name, int(bad))
                if bad:
                    self.assertIn("semantic", receipt["reason"])
                    self.assertIn("1.1", receipt["reason"])
                    self.assertIn("[3, 2]", receipt["reason"])
                    record = evidence.read(self.root / name)["dispatch"]["execution"]
                    self.assertEqual(json.loads(record["stdout"]), WANTED)
                    self.assertEqual(json.loads(record["stage_replay"]["stdout"]), stage_trace.rotate(WANTED))
                    self.assertEqual(json.loads(record["semantic_replay"]["stdout"])["1.1"],
                                     [[3, 1], [6, 4], [3, 2], [1, 3], [6, 5], [4, 6]])
                    self.assertFalse(result["complete"])
                else:
                    self.assertEqual(result["verified_semantics"], {"dispatch": {"1.1": 4}})

    def test_review_enforcement_and_stale_rules(self):
        self.prepare(False)
        self.assertIn("Missing required semantics", self.call(
            "check_evidence.py", "--plan", "--require-semantics", "dispatch", "1.1", code=2))
        self.assertIn("--semantic-replay", self.run_sql(code=2))
        self.prepare()
        plan = self.call("check_evidence.py", "--plan", "--require-semantics", "dispatch", "1.1")
        self.assertIn("--semantic-replay", str(plan))
        self.assertIn("Missing required semantics", self.call(
            "check_evidence.py", "--plan", "--require-semantics", "dispatch", "1.2", code=2))
        preview = self.call("stage_trace.py", "dispatch", "--through", "requirements")["probes"]["1.1"]
        self.assertEqual([p["expected"] for p in preview], [[3, 1], [1, 3], [6, 4], [4, 6]])
        self.assertIsNone(preview[0]["input"][0][6])
        self.assertEqual(preview[1]["input"][0][6], 1)
        self.assertEqual(evidence.read(self.root / "cases.json"), CASES)
        self.spec["stage_trace"]["semantics"]["1.1"].pop()
        stale = self.call("stage_trace.py", "dispatch", "--through", "design", code=1)
        self.assertEqual(stale["return_to"], 3)

    def test_refuse_weak_or_invalid_probes(self):
        for edit in [dict(case=True), dict(case=0), dict(case=3), dict(path=[-1, 6]),
                     dict(path=[False, 6]), dict(path=[0]), dict(path=["urgent"]),
                     dict(same=0), dict(same=1), dict(contrast=[]), dict(expected=[3, 1])]:
            with self.subTest(edit=edit):
                self.spec["stage_trace"]["semantics"] = {"1.1": [dict(RULES["1.1"][0], **edit)]}
                result = self.call("stage_trace.py", "dispatch", "--through", "requirements", code=1)
                self.assertEqual(result["return_to"], 2)
        for bad in [{}, {"1.1": []}, {"1.2": RULES["1.1"]}, {"1.1": [RULES["1.1"][0]] * 2}]:
            self.spec["stage_trace"]["semantics"] = bad
            self.call("stage_trace.py", "dispatch", "--through", "requirements", code=1)

    def test_scalar_claim_overrules_bad_predictions(self):
        spec = self.spec
        spec["_intent_review"] = dict(active=["1.1"])
        spec["intent_review"]["items"]["1.1"]["claim"] = "days >= 30"
        group = dict(case=2, path=[], same=200, contrast=15, expected=False)
        spec["stage_trace"]["semantics"] = {"1.1": [group]}

        def generate():
            return stage_trace.challenges(spec, {"1.1": [29, 30, 31, 32]}, {"1.1": [False, True, True, True]})

        self.assertEqual([p["input"] for p in generate()["1.1"]], [200, 15])
        group["contrast"] = 45
        with self.assertRaisesRegex(ValueError, "disagree with the source"):
            generate()
        self.assertEqual(stage_trace.substitute({"x": [{"score": 1}]}, ["x", 0, "score"], None),
                         {"x": [{"score": None}]})

    def test_contrast_and_evidence_rejection(self):
        self.prepare()
        sql = queries()["old", 1]
        self.write("dispatch.sql", sql)
        result = self.run_sql()
        self.assertTrue(self.audit(result["sha256"])["complete"])
        original = evidence.read(self.root / "run.json")
        for change in ["missing", "reused", "stale", "wrong", "trace", "exit"]:
            with self.subTest(change=change):
                record = copy.deepcopy(original)
                run = record["dispatch"]["execution"]
                replay = run["semantic_replay"]
                if change == "missing":
                    del run["semantic_replay"]
                elif change == "reused":
                    replay["id"] = run["stage_replay"]["id"]
                elif change == "stale":
                    replay["inputs"] = run["stage_replay"]["inputs"]
                elif change == "wrong":
                    replay["stdout"] = run["stdout"]
                elif change == "trace":
                    replay["trace"] = run["trace"]
                else:
                    replay["exit"] = 1
                pin = self.write("changed.json", record)
                self.assertFalse(self.audit(pin, "changed.json", 1)["complete"])
        # A script ignoring urgent=1 for the first row passes both original cases and NULL variants.
        source = (self.root / "work.py").read_text(encoding="utf8")
        self.write("work.py", source.replace("    db = ", "    rows[0][6] = 0\n    db = "))
        self.assertIn("contrast", self.run_sql("ignored.json", 1)["reason"])
        self.assertIn("stale", str(self.audit(result["sha256"], code=1)))


if __name__ == "__main__":
    unittest.main()
