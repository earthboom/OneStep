from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import check_holdout
import holdout
import holdout_chart
import report
import run


class Holdout(unittest.TestCase):
    def test_per_case_chart_counts_and_invalid_evidence(self):
        rows = [dict(arm=a, case=c["id"], repeat=n, status="scored", passed=True,
                     checks=[True] * 4, omissions=0, transfer=False, critical=False,
                     unnecessary_questions=0, seconds=1, commands=1, nonzero=0, input=40,
                     output=7, cached=30, uncached=10)
                for c in report.read(holdout.SOURCE) for a in "ABC" for n in range(1, 4)]
        rows[0].update(passed=False, critical=True)
        metrics = holdout_chart.groups(report.summarize(rows))
        self.assertEqual(metrics[0]["cases"]["handoff"], 2)
        self.assertEqual(metrics[0]["met"], 120)
        self.assertEqual(metrics[1]["total_tokens"], 47)
        with self.assertRaises(ValueError):
            holdout_chart.groups(report.summarize(rows[:-3]))
        rows[0]["critical"] = False
        with self.assertRaises(ValueError):
            holdout_chart.groups(report.summarize(rows))

    def test_isolated_projects(self):
        cases = report.read(holdout.SOURCE)
        self.assertTrue(set(c["id"] for c in cases).isdisjoint(run.RUBRIC))
        with TemporaryDirectory() as temp:
            for c in cases:
                project = Path(temp) / c["id"]
                fixture = holdout.material(c)
                self.assertNotIn("rule", fixture)
                prompt = run.materialize(project, fixture, "A")
                self.assertEqual(prompt, c["request"] + run.SCOPE)
                self.assertEqual(set(run.snapshot(project)), set(c["files"]) | {"request.md"})
                for entry in fixture["entries"]:
                    self.assertIn(entry["source"], c["files"])

    @staticmethod
    def stub_project(project, case, arm):
        # Tiny manifests for scheduling and tamper tests, without copying 60 skill trees.
        project.mkdir(parents=True)
        for name in [*case["files"], "request.md"]:
            (project / name).touch()
        if arm != "A":
            (project / "AGENTS.md").touch()
            for store, prefix in (("knowledge", "K"), ("records", "R")):
                base = project / store
                base.mkdir()
                (base / "index.md").touch()
                if arm == "C":
                    detail = base / case["entries"][0]["domain"]
                    detail.mkdir()
                    (detail / (prefix + "-fixture.md")).touch()
        return case["request"] + run.SCOPE

    def test_order_execution_and_freeze(self):
        with TemporaryDirectory() as temp, patch.object(run, "materialize", self.stub_project), \
                patch.object(holdout.subprocess, "check_output", return_value="test"):
            folder = Path(temp) / "frozen"
            plan = holdout.prepare(folder, True)
            seen = []
            with patch.object(run, "execute", side_effect=lambda d, t, m: seen.append(t)), \
                    patch("builtins.print"):
                holdout.execute(folder, plan)
            self.assertEqual(len(seen), 90)
            self.assertEqual(len({t["id"] for t in seen}), 90)
            for case in plan["rubric"]:
                order = [t["arm"] for t in seen if t["case"] == case]
                for offset in range(3):
                    self.assertEqual(Counter(order[offset::3]), Counter("ABC"))
            report.save(folder / "report.json", report.read(folder / "freeze.json"))
            with self.assertRaisesRegex(ValueError, "90 completed"):
                check_holdout.validate(folder)
            plan["rubric"]["ink"]["checks"][0] = "changed"
            report.save(folder / "plan.json", plan)
            with self.assertRaisesRegex(ValueError, "Changed plan"):
                check_holdout.validate(folder)

    def test_stop_on_error(self):
        with patch.object(run, "execute", return_value=1) as call, patch("builtins.print"):
            with self.assertRaisesRegex(RuntimeError, "CLI failure"):
                holdout.execute(None, {"trials": [dict(repeat=1, case="c", id=str(i)) for i in range(90)]})
            self.assertLessEqual(call.call_count, 3)
