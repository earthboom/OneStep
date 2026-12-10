"""Check evaluator controls, not agent compliance or wording."""

import importlib.util
import io
from pathlib import Path
import tempfile
import unittest


HERE = Path(__file__).parent / "workflow"


def load(name):
    spec = importlib.util.spec_from_file_location("workflow_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prepare = load("prepare")
oracle = load("oracle")


class WorkflowOracleTests(unittest.TestCase):
    def check_candidate(self, source):
        with tempfile.TemporaryDirectory(prefix="onestep-workflow-") as directory:
            Path(directory, "player.py").write_text(source, encoding="utf-8")
            return unittest.TextTestRunner(stream=io.StringIO()).run(oracle.suite(directory))

    def test_original_fault_is_detected_despite_passing_ordinary_playback(self):
        result = self.check_candidate(prepare.PLAYER)
        self.assertEqual(result.testsRun, 6)
        self.assertEqual(len(result.failures), 3)
        self.assertFalse(result.errors)

    def test_naive_early_return_loses_cancellation_and_is_rejected(self):
        candidate = prepare.PLAYER.replace(
            "    def stop(self, now):\n",
            "    def stop(self, now):\n        if not self.playing:\n            return\n",
        )
        result = self.check_candidate(candidate)
        self.assertEqual(len(result.failures), 1)
        self.assertIn("duplicate_cancels_pending_start", result.failures[0][0].id())

    def test_contract_preserving_transition_passes(self):
        candidate = prepare.PLAYER.replace(
            "    def stop(self, now):\n        self.pending_start = None\n",
            "    def stop(self, now):\n        self.pending_start = None\n        if not self.playing:\n            return\n",
        )
        result = self.check_candidate(candidate)
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(result.testsRun, 6)

    def test_blind_requests_do_not_supply_lookup_answers(self):
        for request in prepare.REQUESTS.values():
            self.assertNotIn("K-WORKFLOW", request)
            self.assertNotIn("R-WORKFLOW", request)
            self.assertNotIn("search.py", request)
            self.assertNotIn("oracle", request)


if __name__ == "__main__":
    unittest.main()
