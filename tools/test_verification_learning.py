"""Learning changes the order and estimates only. Exercise the deployed command boundary."""
import hashlib
import json
import unittest

import test_selective_recheck as replay
import verification_learning as target
from requirement_readiness import digest


class History(unittest.TestCase):
    def setUp(self):
        h = self.h = replay.SelectiveReplay()
        self.addCleanup(h.doCleanups)
        h.setUp()

    def train(self, name, *args, code=0):
        h = self.h
        plan = h.cli(*args)
        path = name+"-history.json"
        result = h.cli(*args, "--execute", plan["plan"], "--out", name+".json", "--learning-out", path, code=code)
        self.assertEqual((h.root/(name+".json")).exists(), code == 0)
        raw = (h.root/path).read_bytes()
        self.assertEqual(result["learning_sha256"], hashlib.sha256(raw).hexdigest())
        return ["--learning", path, "--learning-sha256", result["learning_sha256"]], json.loads(raw), result

    def test_recovery_original_failure_and_mutations(self):
        h = self.h
        warm, data, _ = self.train("good")
        self.assertEqual(data["checks"]["checkout"]["pending"], None)
        h.write("limits.py", "def allowed(n):\n    return n <= 10\n")
        bad, data, failure = self.train("bad", *warm, code=1)
        self.assertEqual(failure["learning_candidates"], ["checkout"])
        start, end = failure["timings_ms"]["other"]
        self.assertAlmostEqual(failure["cost_mae_ms"], abs(end-start-data["checks"]["other"]["durations_ms"][0]),
                               delta=.01)
        self.assertEqual(failure["waiting"], {"end": ["checkout"]})
        self.assertEqual(len(data["checks"]["end"]["durations_ms"]), 1)
        self.assertNotIn("sha256", failure)
        self.assertIsNotNone(data["checks"]["checkout"]["pending"])
        self.assertEqual(h.cli(*bad)["schedule"]["tasks"]["checkout"]["weight"], 3)
        h.write("limits.py", "def allowed(n):\n    return 0 <= n and n < 10\n")
        fixed, data, r = self.train("fixed", *bad)
        plan = h.cli(*fixed)
        self.assertEqual(plan["reuse"], [])
        check = plan["schedule"]["tasks"]["checkout"]
        self.assertEqual(check["learning"]["recoveries"], 1)
        self.assertEqual(check["learning"]["cost_samples"], 2)
        self.assertGreater(check["weight"], 3)
        self.assertEqual(check["source"], "learning")
        flags = ["--baseline", "fixed.json", "--trusted", r["sha256"]]
        self.assertEqual(h.cli(*flags, *fixed)["execute"], [])
        _, later, reused = self.train("reused", *flags, *fixed)
        self.assertEqual(later["checks"], data["checks"])
        self.assertEqual(reused["trials"], 0)
        self.assertEqual(h.cli("--baseline", fixed[1], "--trusted", fixed[3])["fallback"], "no_verified_runs")

    def test_bad_pin_stale_plan_and_no_output_collision(self):
        h = self.h
        plain = h.cli()
        flags, data, _ = self.train("good")
        self.assertIn(b"Stale plan", h.cli(*flags, "--execute", plain["plan"], "--out", "no.json", code=2))
        self.assertIn(b"execution context", h.cli(*flags, "--context", "other", code=2))
        self.assertIn(b"Pair", h.cli(*flags[:2], code=2))
        self.assertIn(b"distinct", h.cli("--execute", plain["plan"], "--out", "a.json",
                                        "--learning-out", "a.json", code=2))
        data["checks"]["checkout"]["durations_ms"] = [False]
        h.write(flags[1], json.dumps(data))
        self.assertIn(b"trusted", h.cli(*flags, code=2))
        flags[-1] = hashlib.sha256((h.root/flags[1]).read_bytes()).hexdigest()
        self.assertIn(b"Invalid learning", h.cli(*flags, code=2))

    def test_changed_test_or_policy_is_cold(self):
        h = self.h
        flags, _, _ = self.train("first")
        h.write("checks.py", "from adapter import check\nassert check(9)\nprint('ok')")
        tasks = h.cli(*flags)["schedule"]["tasks"]
        self.assertNotIn("learning", tasks["checkout"])
        self.assertNotIn("learning", tasks["end"])
        self.assertIn("learning", tasks["other"])
        h.write("checks.py", "from adapter import check\nassert check(9) and not check(10)\nprint('ok')")
        h.write("policy.txt", (h.root/"policy.txt").read_text()+"\n")
        self.assertNotIn("learning", h.cli(*flags)["schedule"]["tasks"]["checkout"])

    def test_runtime_error_is_not_a_defect(self):
        h = self.h
        h.write("other.py", "raise RuntimeError('broken test')")
        flags, data, r = self.train("error", code=1)
        self.assertEqual(r["failed"], {"other": "runtime_error"})
        self.assertEqual(r["learning_candidates"], [])
        self.assertEqual(data["checks"]["other"]["observations"], [])
        self.assertEqual(h.cli(*flags)["schedule"]["tasks"]["other"]["source"], "default")

    def test_mandatory_control_is_preserved(self):
        h = self.h
        h.specs["other"].update(risks=["incorrect approval"], control=dict(case="negative", expected="deny"),
                                estimate_ms=300)
        h.write("other.py", """print('{"primary":"other","control":"deny"}')""")
        flags, _, r = self.train("initial")
        plan = h.cli(*flags, "--baseline", "initial.json", "--trusted", r["sha256"], "--budget-ms", "1")
        self.assertEqual(plan["execute"], ["other"])
        check = plan["schedule"]["tasks"]["other"]
        self.assertEqual((check["weight"], check["ms"], check["source"]), (12, 300, "declared"))


class Window(unittest.TestCase):
    def test_no_growth_on_retries_decay_and_cost(self):
        row = dict(observations=[], pending=None, durations_ms=[], signature=digest("id"))

        def observe(index, outcome, ms=10):
            target.update(row, digest(index), outcome, ms)
            target.validate(row)
            task = dict(weight=3, source="default")
            target.adjust(task, row)
            return task

        observe(0, "candidate")
        self.assertEqual(observe(0, "pass")["weight"], 3)
        observe(1, "candidate")
        observe(1, "candidate")
        hot = observe(2, "pass")
        self.assertEqual(hot["learning"]["recoveries"], 1)
        self.assertEqual(observe(2, "pass")["weight"], hot["weight"])
        self.assertLess(observe(3, "pass")["weight"], hot["weight"])
        for i in range(4, 30):
            final = observe(i, "pass", i)
        self.assertEqual(final["weight"], 3)
        self.assertEqual(final["ms"], 27)
        self.assertEqual(len(row["observations"]), target.WINDOW)
        self.assertEqual(len(row["durations_ms"]), 5)

    def test_exclude_mutation_and_infrastructure_failures(self):
        for status, mutant in [("timeout", None), ("invalid", None), ("assertion", "injected"), ("match", None)]:
            row = dict(confirmations=[dict(trials=[dict(run="trial", result=status, mutant=mutant)])])
            self.assertFalse(target.behavioral_failure(row, "baseline_failed"))
        self.assertTrue(target.behavioral_failure(dict(original=dict(run="a", result="mismatch")), "mismatch"))
