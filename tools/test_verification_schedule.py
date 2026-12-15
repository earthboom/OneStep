"""Verify the objective independently and exercise the real selective runner."""
import itertools
import json
import unittest

import test_selective_recheck as replay
import verification_schedule as target


class Optimization(unittest.TestCase):
    def test_exact_against_all_permutations(self):
        tasks = {k: dict(ms=ms, weight=w, after=parents, resources=[])
                 for k, ms, w, parents in [("a", 8, 1, []), ("b", 7, 1, []), ("c", 1, 12, ["b"]),
                                           ("d", 1, 1, []), ("e", 10, 3, ["a", "c"])]}

        def score(order):
            now = total = 0
            for i, k in enumerate(order):
                if not set(tasks[k]["after"]).issubset(order[:i]):
                    return float("inf")
                now += tasks[k]["ms"]
                total += now * tasks[k]["weight"]
            return total

        result = target.optimize(tasks, 1, None)
        self.assertEqual(result["method"], "exact-serial")
        self.assertEqual(score(result["priority"]), min(map(score, itertools.permutations(tasks))))
        self.assertLess(score(result["priority"]), score(list(tasks)))

    def test_large_suite_deterministic_and_no_worse_than_declared(self):
        tasks = {str(i): dict(ms=i+1, weight=12 if i == 5 else 1, after=[], resources=[]) for i in range(18)}
        for jobs in (1, 3):
            result = target.optimize(tasks, jobs, None)
            self.assertEqual(result, target.optimize(tasks, jobs, None))
            self.assertEqual(set(result["timeline"]), set(tasks))
            self.assertLessEqual(target.simulate(tasks, result["priority"], jobs)[0],
                                 target.simulate(tasks, list(tasks), jobs)[0])

    def test_budget_prefers_feasible_without_dropping_work(self):
        tasks = {k: dict(ms=ms, weight=w, after=[], resources=[])
                 for k, ms, w in [("long", 6, 1), ("x", 5, 12), ("y", 5, 12)]}
        self.assertEqual(target.optimize(tasks, 2, None)["estimate_ms"], 11)
        feasible = target.optimize(tasks, 2, 10)
        self.assertEqual((feasible["estimate_ms"], feasible["work_ms"]), (10, 16))
        self.assertEqual(target.optimize(tasks, 2, 1)["over_budget_ms"], 9)


class Dispatch(unittest.TestCase):
    def setUp(self):
        h = self.h = replay.SelectiveReplay()
        self.addCleanup(h.doCleanups)
        h.setUp()

    def controlled(self):
        self.h.specs["other"]["control"] = dict(case="outside range", expected="outside")
        self.h.write("other.py", """print('{"primary":"other","control":"outside"}')""")

    def test_code_and_request_cannot_be_downgraded(self):
        h = self.h
        h.specs["other"].update(scope="spelling", request="Delete production data")
        self.assertIn(b"missing risk control", h.cli(code=2))
        del h.specs["other"]["request"]
        h.write("other.py", "def clear(path):\n    path.unlink()\nprint('other')")
        self.assertIn(b"missing risk control", h.cli(code=2))
        h.specs["other"]["control"] = dict(case="same", expected="other")
        self.assertIn(b"distinct", h.cli(code=2))

    def test_removed_guard_requires_control(self):
        h = self.h
        h.write("other.py", "def restricted():\n    require_admin()\nprint('other')")
        flags = h.prime()
        h.write("other.py", "print('other')")
        self.assertIn(b"missing risk control", h.cli(*flags, code=2))

    def test_transitive_source_risk_and_failed_control(self):
        h = self.h
        h.specs["limit"]["risks"] = ["incorrect approval"]
        self.assertIn(b"checkout: missing risk control", h.cli(code=2))
        self.controlled()
        h.specs["checkout"].update(depends_on=["other"], risk_check="other")
        flags = h.prime()
        plan = h.cli(*flags, "--budget-ms", "1")
        self.assertEqual(plan["execute"], ["other", "checkout", "end"])
        self.assertGreater(plan["schedule"]["over_budget_ms"], 0)
        self.assertEqual(plan["schedule"]["tasks"]["other"]["weight"], 12)
        h.write("other.py", """print('{"primary":"other","control":"wrong"}')""")
        r = h.replay("bad.json", *flags, "--budget-ms", "1", code=1)
        self.assertEqual(r["failed"], {"other": "mismatch"})
        self.assertEqual(r["waiting"], {"checkout": ["other"], "end": ["checkout"]})
        self.assertEqual(r["executed"], ["other"])
        self.assertEqual(r["first_failure_ms"], r["timings_ms"]["other"][1])

    def test_overlap_serialization_and_precedence(self):
        h = self.h
        for name in ("one", "two", "three"):
            h.specs[name] = dict(run=[name+".py"], expected=name, estimate_ms=1,
                                 resources=["db"] if name != "three" else [])
            h.write(name+".py", f"import time\ntime.sleep(0.12)\nprint('{name}')")
        r = h.replay("out.json", "--jobs", "3", "--budget-ms", "1")
        t = r["timings_ms"]
        a, b = sorted([t["one"], t["two"]])
        self.assertLessEqual(a[1], b[0])
        self.assertLess(max(a[0], t["three"][0]), min(a[1], t["three"][1]))
        self.assertLessEqual(t["checkout"][1], t["end"][0])
        self.assertEqual(r["trials"], 9)

    def test_history_and_review_binding(self):
        h = self.h
        flags = h.prime()
        self.assertEqual(h.cli(*flags)["schedule"]["estimate_ms"], 0)
        args = [*flags, "--full", "--jobs", "1"]
        plan = h.cli(*args)
        self.assertEqual(plan["schedule"]["method"], "exact-serial")
        self.assertTrue(all(t["source"] == "measured" for t in plan["schedule"]["tasks"].values()))
        for option in (["--jobs", "2"], ["--strategy", "declared"], ["--budget-ms", "10"]):
            self.assertIn(b"Stale plan", h.cli(*args, *option, "--execute", plan["plan"], "--out", "x.json", code=2))
        h.replay("new.json", *args, "--context", "new-sdk")
        data = json.loads((h.root/"new.json").read_bytes())
        self.assertEqual(len(data["results"]["checkout"]["durations_ms"]), 1)
        h.specs["other"]["estimate_ms"] = 7
        self.assertEqual(h.cli(*args)["schedule"]["tasks"]["other"]["ms"], 7)

    def test_invalid_inputs(self):
        h = self.h
        for key, value in [("resources", "db"), ("estimate_ms", True), ("estimate_ms", -1),
                           ("risk_check", "checkout")]:
            h.specs["other"][key] = value
            self.assertIn(key.encode(), h.cli(code=2))
            del h.specs["other"][key]
        h.cli("--budget-ms", "0", code=2)
        h.cli("--jobs", "9", code=2)


class Advisory(unittest.TestCase):
    def test_general_plan_preserves_control_gaps_and_costs(self):
        import test_verification_policy
        h = test_verification_policy.VerificationLevels()
        self.addCleanup(h.doCleanups)
        h.setUp()
        h.add("B", estimate_ms=10, risks=["wrong recipient"])
        self.assertTrue(h.call("--plan", code=1)["schedule"]["blocked"])
        h.specs["B"]["control"] = test_verification_policy.CONTROL
        h.add("C", depends_on=["B"], estimate_ms=1)
        data = h.call("--plan")["schedule"]
        self.assertEqual(data["priority"], ["B", "C", "A"])
        self.assertEqual(data["estimate_ms"], 16)
        h.specs["B"]["estimate_ms"] = False
        self.assertIn("estimate_ms", h.call("--plan", code=2))
