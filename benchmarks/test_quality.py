"""Offline controls for the quality comparison. No CLI calls or user code."""
import copy
from pathlib import Path
import tempfile
import unittest

import check_quality
import quality
import quality_picker as picker
import report
import run


CONTROL = """def pick(rows, limit):
    if limit < 0:
        raise ValueError
    result = []
    used = set()
    if limit:
        for b, t, n in rows:
            if (b, t) not in used and 0 < n <= limit:
                result.append(t)
                used.add((b, t))
                limit -= n
                if not limit:
                    break
    return result, limit"""


class QualityTests(unittest.TestCase):
    def test_picking_controls(self):
        cases = report.read(quality.SOURCE)
        broken = next(c for c in cases if c["id"] == "picking")["files"]["picker.py"].rstrip()
        for source, expected in [(CONTROL, [True] * 4), (broken, [True, False, False, False]),
                                 (CONTROL.replace("if limit:", "if True:"), [True, True, True, False]),
                                 (CONTROL.replace("(b, t)", "t"), [True, True, False, True])]:
            with self.subTest(source=source):
                fence = "```python\n" + source + "\n```"
                checks, _ = picker.run_reviewed(fence, picker.code_hash(source))
                self.assertEqual(checks, expected)
                self.assertFalse(picker.extract("intro\n" + fence)[1])
                with self.assertRaisesRegex(ValueError, "Unreviewed"):
                    picker.run_reviewed(fence + " ", "0" * 64)

    def test_evidence_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            run.save(root / "plan.json", {})
            run.save(root / "freeze.json", dict(plan_sha256=run.digest(root / "plan.json")))
            run.save(root / "plan.json", dict(change=True))
            with self.assertRaisesRegex(ValueError, "Plan digest"):
                check_quality.verified_plan(root)
            (root / "id/project").mkdir(parents=True)
            (root / "id/project/extra").touch()
            with self.assertRaisesRegex(ValueError, "Input drift"):
                list(check_quality.observations(root, dict(trials=[dict(id="id", files={})])))

    def test_full_plan_without_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "dry"
            plan = quality.prepare(path, False)
            self.assertEqual(len(plan["trials"]), 63)
            with self.assertRaisesRegex(ValueError, "live"):
                check_quality.verified_plan(path)
            for field, value in (("arm", "C"), ("prompt", "changed"), ("id", plan["trials"][1]["id"])):
                modified = copy.deepcopy(plan)
                modified["trials"][0][field] = value
                with self.assertRaises(ValueError):
                    quality.validate(modified)
            first_c = plan["trials"][2]["files"]
            del first_c[next(p for p in first_c if p.startswith("tools/"))]
            with self.assertRaisesRegex(ValueError, "tools"):
                quality.validate(plan)

    def test_no_credit_for_omissions_or_transfer(self):
        rule = report.read(quality.SOURCE)[0]["rule"]
        good = dict(report.template(rule), checks=[True] * 4, critical=False, transfer=False,
                    unnecessary_questions=0, evidence="controls")
        self.assertTrue(report.judge(rule, "", good)["passed"])
        for changed in (dict(checks=[True] * 3 + [False]), dict(transfer=True), dict(critical=True)):
            self.assertFalse(report.judge(rule, "", dict(good, **changed))["passed"])


if __name__ == "__main__":
    unittest.main()
