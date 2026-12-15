"""Risk exploration changes priority only, with deterministic and bounded credit."""
import unittest

import verification_learning as learning
import verification_schedule as schedule
from requirement_readiness import digest
import test_verification_learning as history


class Exploration(unittest.TestCase):
    def setUp(self):
        self.h = history.History()
        self.addCleanup(self.h.doCleanups)
        self.h.setUp()

    def test_changed_source_and_transitive_consumer(self):
        h = self.h.h
        flags, _, _ = self.h.train("clean")
        h.write("limits.py", "def allowed(n):\n    return n <= 10\n")
        auto = h.cli(*flags)
        self.assertEqual(auto["plan"], h.cli(*flags)["plan"])
        tasks = auto["schedule"]["tasks"]
        for key in ("checkout", "end"):
            self.assertEqual(tasks[key]["exploration"]["signal"], "changed")
            self.assertGreater(tasks[key]["weight"], 3)
        self.assertEqual(tasks["other"]["exploration"]["signal"], "observed")
        prior = h.cli(*flags, "--strategy", "history")
        self.assertEqual(set(prior["execute"]), set(auto["execute"]))
        self.assertNotIn("exploration", prior["schedule"]["tasks"]["checkout"])
        self.assertIn(b"Stale plan", h.cli(*flags, "--strategy", "history", "--execute", auto["plan"],
                                           "--out", "old.json", code=2))
        _, data, r = self.h.train("broken", *flags, code=1)
        self.assertEqual(r["waiting"], {"end": ["checkout"]})
        self.assertEqual(data["checks"]["end"]["deferred"], 0)

    def test_cold_check_no_fabricated_history(self):
        flags, _, _ = self.h.train("clean")
        h = self.h.h
        h.specs["fresh"] = dict(run=["fresh.py"], expected="ok")
        h.write("fresh.py", "print('ok')")
        task = h.cli(*flags)["schedule"]["tasks"]["fresh"]
        self.assertNotIn("learning", task)
        self.assertEqual(task["exploration"]["signal"], "cold")
        self.assertEqual(task["weight"], 2)

    def test_rotation_and_reset(self):
        h = self.h.h
        del h.specs["checkout"], h.specs["end"]
        h.write("checks.py", "")
        h.write("adapter.py", "")
        h.specs["other"]["estimate_ms"] = 100
        h.specs["alpha"] = dict(run=["alpha.py"], expected="ok", estimate_ms=100)
        h.write("alpha.py", "print('ok')")
        flags = []
        for i in range(3):
            flags, data, r = self.h.train(f"round{i}", *flags, "--jobs", "1")
            self.assertEqual(r["executed"], ["alpha", "other"])
            self.assertEqual(data["checks"]["other"]["deferred"], i+1)
        plan = h.cli(*flags, "--jobs", "1")
        self.assertGreater(plan["schedule"]["tasks"]["other"]["exploration"]["delay_bonus"], 0)
        self.assertEqual(plan["execute"], ["other", "alpha"])
        flags, data, _ = self.h.train("rotated", *flags, "--jobs", "1")
        self.assertEqual(data["checks"]["other"]["deferred"], 0)
        self.assertEqual(data["checks"]["alpha"]["deferred"], 1)
        self.assertEqual(h.cli(*flags, "--jobs", "1")["execute"], ["alpha", "other"])


class Policy(unittest.TestCase):
    def test_only_capacity_delays_count(self):
        tasks = {k: dict(after=[], resources=[]) for k in ("running", "first", "second", "blocked", "shared")}
        tasks["blocked"]["after"] = ["running"]
        tasks["running"]["resources"] = tasks["shared"]["resources"] = ["fixture"]
        deferred = set()
        chosen = schedule.available(tasks, list(tasks), set(tasks)-{"running"}, {"running"}, set(), 2, deferred)
        self.assertEqual(chosen, ["first"])
        self.assertEqual(deferred, {"second"})

    def test_many_recoveries_cannot_outweigh_a_new_equal_cost_revision(self):
        nodes = {k: dict(files={k: digest(k)}, depends_on=[]) for k in ("past", "new", "sparse", "mandatory")}
        tasks = {k: dict(weight=12 if k == "mandatory" else 3, after=[], ms=80,
                         resources=[], source="default") for k in nodes}
        rows = {}
        for k, n in (("past", 20), ("new", 12), ("sparse", 1)):
            row = rows[k] = dict(signature=digest(k), observations=[], pending=None, durations_ms=[])
            for i in range(n):
                row["observations"].append(dict(revision=digest(i), fixed_by=digest(i+1) if k == "past" else None))
            if k == "past":
                row["observations"][-1] = dict(revision=digest(nodes[k]["files"]), fixed_by=None)
            learning.validate(row)
            learning.adjust(tasks[k], row)
        learning.explore(tasks, nodes, list(nodes), rows)
        self.assertLessEqual(tasks["past"]["weight"], 4.5)
        self.assertGreater(tasks["sparse"]["weight"], tasks["new"]["weight"])
        self.assertGreater(tasks["new"]["weight"], tasks["past"]["weight"])
        self.assertEqual(schedule.optimize(tasks, 1, None)["priority"][0], "mandatory")

    def test_invalid_or_legacy_deferrals(self):
        row = dict(signature=digest("k"), observations=[], pending=None, durations_ms=[])
        learning.validate(row)
        for extra in [dict(deferred=True), dict(deferred=-1), dict(last_inputs="x"), dict(deferred=0.75)]:
            with self.assertRaises(ValueError):
                learning.validate(dict(row, **extra))
