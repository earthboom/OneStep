"""Offline acceptance tests for the matched transfer experiment."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import transfer


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / "experiment"
        self.cases = json.loads(transfer.SUITE.read_text(encoding="utf-8"))

    def test_matched_conditions(self):
        trials = transfer.prepare(self.folder, "offline")["trials"]
        self.assertEqual(len(trials), 5 * len(self.cases))
        for case in self.cases:
            arms = {t["arm"]: t for t in trials if t["case"] == case["name"]}
            self.assertEqual(set(arms), set("ABCDE"))
            self.assertEqual(arms["D"]["files"], arms["E"]["files"])
            self.assertEqual(len(arms["D"]["files"]), 2 * len(self.cases))
            self.assertEqual(arms["C"]["prompt"], arms["D"]["prompt"])
            for arm, t in arms.items():
                self.assertEqual(case["task"], t["prompt"].split("\nTASK\n")[-1])
                self.assertEqual(case["lesson"][1] in t["prompt"], arm == "E")
                self.assertNotIn(case["obsolete"], t["prompt"])
                self.assertEqual(bool(t["files"]), arm in "DE")

    def test_checks_are_independent(self):
        case = self.cases[0]
        result = dict(case["expected"], probe="unknown")
        self.assertTrue(transfer.score(json.dumps(result), case, "A")["passed"])
        scored = transfer.score(json.dumps(result), case, "D")
        self.assertTrue(scored["core"])
        self.assertFalse(scored["passed"])
        self.assertFalse(transfer.score("not JSON", case, "A")["core"])
        self.assertTrue(transfer.score(json.dumps(case["expected"]), case, "E")["passed"])
        stale = dict(result, probe=case["obsolete"])
        self.assertTrue(transfer.score(json.dumps(stale), case, "D")["obsolete"])
        wrong = dict(self.cases[2]["expected"], key=0)
        self.assertFalse(transfer.score(json.dumps(wrong), self.cases[2], "E")["passed"])

    def test_incomplete_call_never_retried(self):
        plan = transfer.prepare(self.folder, "offline")
        path = self.folder / plan["trials"][0]["id"]
        (path / "events.jsonl").touch()
        with patch.object(transfer.run, "execute") as execute:
            with self.assertRaises(RuntimeError):
                transfer.measure(self.folder, plan)
            execute.assert_not_called()

    def test_failed_command_cannot_establish_retrieval(self):
        f = Path(self.tmp.name) / "events.jsonl"
        item = dict(type="command_execution", exit_code=1, aggregated_output="X-91")
        f.write_text(json.dumps(dict(type="item.completed", item=item)), encoding="utf-8")
        self.assertFalse(transfer.observed_note(f.parent, "X-91"))
        item["exit_code"] = 0
        f.write_text(json.dumps(dict(type="item.completed", item=item)), encoding="utf-8")
        self.assertTrue(transfer.observed_note(f.parent, "X-91"))
