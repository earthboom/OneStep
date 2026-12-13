import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import report
import run


class Projects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = Path(cls.temp.name) / "run"
        cls.plan = run.prepare(cls.folder, list(run.RUBRIC), 1, None)

    def test_project_boundaries(self):
        self.assertEqual(len(self.plan["trials"]), 15)
        for trial in self.plan["trials"]:
            project = self.folder / trial["id"] / "project"
            self.assertTrue((project / ".git").is_dir())
            self.assertEqual((project / "request.md").read_text(encoding="utf-8"), trial["prompt"] + "\n")
            files = trial["files"]
            self.assertFalse(any(k.endswith(("rubric.json", "oracle.py", ".kr.md")) for k in files))
            self.assertEqual("skills/vegabond-knowledge/scripts/search.py" in files, trial["arm"] != "A")
            self.assertEqual("records/code/R-WORKFLOW-LEGACY-FADE.md" in files,
                             trial["case"] == "review" and trial["arm"] == "C")
            self.assertEqual(any(k.startswith("knowledge/") for k in files), trial["arm"] != "A")
        with self.assertRaises(FileExistsError):
            run.prepare(self.folder, ["review"], 1, None)

    def test_unequal_inputs_rejected(self):
        for path in ("player.py", "agents/vegabond-agent.md", "records/code/extra.md"):
            plan = copy.deepcopy(self.plan)
            plan["trials"][1]["files"][path] = "changed"
            with self.assertRaises(ValueError):
                run.verify_inputs(plan)

    def test_guidance_can_change_but_inputs_must_match(self):
        first = report.describe(self.plan)
        plan = copy.deepcopy(self.plan)
        for trial in plan["trials"]:
            if trial["arm"] != "A":
                trial["files"]["AGENTS.md"] = "revision"
        second = report.describe(plan)
        self.assertEqual(first["protocol"], second["protocol"])
        self.assertNotEqual(first["guidance"], second["guidance"])
        plan["trials"][0]["prompt"] += "!"
        self.assertNotEqual(first["protocol"], report.describe(plan)["protocol"])

    def test_missing_duplicate_arm_and_duplicate_key(self):
        for field in ("arm", "id"):
            plan = copy.deepcopy(self.plan)
            plan["trials"][1][field] = plan["trials"][0][field]
            with self.assertRaises(ValueError):
                report.collect(self.folder, plan)

    def test_dry_plan_never_scores(self):
        rows = report.collect(self.folder, self.plan)
        self.assertEqual(report.summarize(rows)["counts"], {"unfinished": 15})
        self.assertEqual(len(report.read(self.folder / "ratings.json")), 12)

    def test_rotation(self):
        with TemporaryDirectory() as temp:
            plan = run.prepare(Path(temp) / "new", ["spacing-only"], 3, None)
            self.assertEqual("".join(t["arm"] for t in plan["trials"]), "ABCBCACAB")


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.events = self.folder / "events.jsonl"
        self.answer = self.folder / "answer.txt"
        self.rule = run.RUBRIC["spacing-only"]
        self.answer.write_text(self.rule["exact"] + "\n", encoding="utf-8")
        self.commands = [
            dict(type="item.completed", item=dict(type="command_execution", exit_code=0)),
            dict(type="item.completed", item=dict(type="command_execution", exit_code=1)),
            dict(type="item.completed", item=dict(type="agent_message", text=self.rule["exact"])),
            dict(type="turn.completed", usage=dict(input_tokens=90, cached_input_tokens=60, output_tokens=8))]
        self.write()

    def write(self):
        self.events.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in self.commands),
                               encoding="utf-8")
        run.save(self.folder / "execution.json", dict(exit=0, unchanged=True, seconds=2.04,
                 events=run.digest(self.events), answer=run.digest(self.answer)))

    def test_usage_and_exact_control(self):
        metrics, text = report.observe(self.folder)
        self.assertEqual((metrics["commands"], metrics["nonzero"], metrics["uncached"]), (2, 1, 30))
        self.assertTrue(report.judge(self.rule, text, None)["passed"])
        for altered in (text + " ", "결과\n" + text, text.replace("문을 ", "문을")):
            self.assertFalse(report.judge(self.rule, altered, None)["passed"])

    def test_missing_or_invalid_usage(self):
        self.commands[-1]["usage"]["cached_input_tokens"] = 100
        self.write()
        with self.assertRaises(ValueError):
            report.observe(self.folder)
        self.commands.pop()
        self.write()
        with self.assertRaises(ValueError):
            report.observe(self.folder)

    def control(self, name):
        folder = self.folder / name
        plan = run.prepare(folder, ["spacing-only"], 1, None)
        for trial in plan["trials"]:
            for source in (self.events, self.answer, self.folder / "execution.json"):
                shutil.copyfile(source, folder / trial["id"] / source.name)
        return folder, plan

    def test_report_cli_compares_two_controls(self):
        previous, _ = self.control("previous")
        current, _ = self.control("current")
        command = [sys.executable, "-B", str(run.HERE / "report.py")]
        subprocess.run(command + [str(previous)], check=True, capture_output=True)
        baseline = previous / "report.json"
        subprocess.run(command + [str(current), "--baseline", str(baseline)], check=True, capture_output=True)
        result = report.read(current / "report.json")
        self.assertEqual(result["comparison"]["C"]["mean_delta"]["seconds"], 0)
        self.assertIn("Change from", (current / "report.md").read_text(encoding="utf-8"))
        same = subprocess.run(command + [str(previous), "--baseline", str(baseline)], capture_output=True)
        self.assertNotEqual(same.returncode, 0)
        self.assertIn(b"different run", same.stderr)

    def test_complete_control_then_modified_input(self):
        folder, plan = self.control("new")
        first = report.summarize(report.collect(folder, plan))
        self.assertEqual(first["matched"], 1)
        self.assertEqual(first["arms"]["B"]["passed"], 1)
        (folder / plan["trials"][0]["id"] / "project/request.md").write_text("changed", encoding="utf-8")
        second = report.summarize(report.collect(folder, plan))
        self.assertEqual(second["matched"], 0)
        self.assertEqual(second["counts"], {"blocked": 1, "scored": 2})

    def test_tampered_and_mismatched_answer(self):
        self.answer.write_text("other", encoding="utf-8")
        with self.assertRaises(ValueError):
            report.observe(self.folder)
        self.write()
        with self.assertRaises(ValueError):
            report.observe(self.folder)

    def test_runner_uses_only_the_request(self):
        project = self.folder / "key/project"
        project.mkdir(parents=True)
        trial = dict(id="key", files={}, prompt="한글")
        with patch.object(run.subprocess, "run") as launch:
            launch.return_value.returncode = 1
            self.assertEqual(run.execute(self.folder, trial, "model"), 1)
            args, kw = launch.call_args
            self.assertEqual(kw["input"], "한글".encode())
            self.assertEqual(kw["cwd"], project)
            self.assertIn("read-only", args[0])
            self.assertIn("--ephemeral", args[0])
            with self.assertRaises(FileExistsError):
                run.execute(self.folder, trial, "model")
            launch.assert_called_once()


class Ratings(unittest.TestCase):
    def test_comparison_requires_compatible_complete_trials(self):
        previous = dict(protocol="fixed", scorer="fixed", environment={"model": "fixed"}, matched=1,
                        trials=[dict(case="example", repeat=1, arm=arm, status="scored",
                                     passed=True, omissions=0, commands=5, seconds=7, uncached=20,
                                     output=30) for arm in "ABC"])
        current = copy.deepcopy(previous)
        current["trials"][2].update(passed=False, omissions=1, seconds=10)
        change = report.compare(previous, current)
        self.assertEqual(change["C"]["lost"], ["example #1"])
        self.assertEqual(change["C"]["mean_delta"]["seconds"], 3)
        for key in ("protocol", "environment", "scorer"):
            with self.assertRaises(ValueError):
                report.compare(previous, dict(current, **{key: "other"}))
        current["trials"][0]["status"] = "blocked"
        with self.assertRaises(ValueError):
            report.compare(previous, current)

    def test_grade_requires_evidence_and_no_critical_error(self):
        rule = run.RUBRIC["review"]
        rating = report.template(rule)
        self.assertEqual(report.judge(rule, "", rating)["status"], "pending")
        rating.update(checks=[True] * 4, critical=False, transfer=False, unnecessary_questions=0)
        with self.assertRaises(ValueError):
            report.judge(rule, "", rating)
        rating["evidence"] = "See run item 3 and answer"
        self.assertTrue(report.judge(rule, "", rating)["passed"])
        for change in [dict(critical=True), dict(transfer=True), dict(checks=[True] * 3 + [False])]:
            self.assertFalse(report.judge(rule, "", dict(rating, **change))["passed"])
        self.assertEqual(report.judge(rule, "", dict(rating, blocked="access"))["status"], "blocked")

    def test_use_only_matched_triples(self):
        rows = [dict(id=f"{i}{arm}", case="case", repeat=i, arm=arm, status="scored",
                     passed=i == 2 or arm != "A", omissions=0, critical=False, transfer=False,
                     unnecessary_questions=0, seconds=i, commands=2, input=50, cached=40, output=5,
                     uncached=10, nonzero=0) for i in (1, 2, 3) for arm in "ABC"]
        rows[-1]["status"] = "blocked"
        data = report.summarize(rows)
        self.assertEqual(data["matched"], 2)
        self.assertEqual(data["arms"]["A"]["mean"]["seconds"], 1.5)
        self.assertEqual(data["arms"]["A"]["mixed_cases"], ["case"])
        self.assertEqual(data["pairs"]["AB"], dict(gains=1, losses=0, ties=1))
        self.assertIn("blocked", report.render(data, "model"))
