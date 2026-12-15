"""Decision tables, independent previews and replay of generated combinations."""
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

import mutation_evidence as mutation
from requirement_cases import plan
import test_mutation_evidence as original


def rule():
    return dict(source="member rule", function="app.rate", caller="test.py",
                parameters=["int", "bool"], returns="bool",
                cases=[[[9, True], True], [[10, False], False], [[11, True], False]],
                decision=dict(domains=[{"min": 0, "max": 20}, [True, False]],
                              rules=[dict(when=[[0, "<", 10], [1, "==", True]], expected=True)],
                              otherwise=False))


class DecisionTests(unittest.TestCase):
    def test_exact_grid_and_repeat(self):
        spec = rule()
        report = plan(spec)
        self.assertEqual(report["axes"], [[0, 1, 9, 10, 11, 19, 20], [True, False]])
        self.assertEqual((report["total"], report["added"], report["rule_hits"]), (14, 11, [3]))
        self.assertIn([[10, True], False], report["missing"])
        self.assertNotIn([[9, True], True], report["missing"])
        spec["cases"].extend(report["missing"])
        self.assertEqual(plan(spec)["missing"], [])

    def test_exclusions_and_argument_references(self):
        spec = dict(parameters=["int", "int"], returns="string", decision=dict(
            domains=[dict(min=0, max=20), [7, 10]], exclude=[[[0, ">", {"arg": 1}]]],
            rules=[dict(when=[[0, "==", {"arg": 1}]], expected="equal")], otherwise="less"))
        rows = plan(spec)["missing"]
        for n in (7, 10):
            self.assertIn([[n, n], "equal"], rows)
            self.assertIn([[n-1, n], "less"], rows)
            self.assertFalse(any(x > y for (x, y), _ in rows))
        self.assertEqual(plan(dict(spec, cases=rows))["added"], 0)

    def test_double_neighbors_and_array_choices(self):
        spec = dict(parameters=["double", "int[]"], returns="string[]", decision=dict(
            domains=[dict(min=-1.0, max=1.0), [[], [1, 2]]],
            rules=[dict(when=[[0, ">", 0.0], [1, "!=", []]], expected=["yes"])], otherwise=[]))
        data = plan(spec)
        self.assertIn([[math.nextafter(0.0, math.inf), [1, 2]], ["yes"]], data["missing"])
        self.assertIn([[math.nextafter(0.0, -math.inf), [1, 2]], []], data["missing"])
        self.assertIn([[0.0, [1, 2]], []], data["missing"])

    def test_signed_limits_and_threshold_from_constraint(self):
        low, high = -(2**31), 2**31-1
        spec = rule()
        spec["decision"].update(domains=[dict(min=low, max=high), [True, False]],
                                exclude=[[[0, "==", -7]]])
        data = plan(spec)
        self.assertEqual(data["axes"][0], [low, low+1, -8, -7, -6, 9, 10, 11, high-1, high])
        self.assertEqual(data["excluded"], 2)

    def test_missing_conflicting_and_unreachable(self):
        spec = rule()
        table = spec["decision"]
        del table["otherwise"]
        with self.assertRaisesRegex(ValueError, "Missing expected"):
            plan(spec)
        table["otherwise"] = False
        table["rules"].append(dict(when=[[0, "==", 9]], expected=False))
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            plan(spec)
        table["rules"][-1]["when"] = [[0, ">", 20]]
        with self.assertRaisesRegex(ValueError, "No allowed sample"):
            plan(spec)

    def test_reject_inconsistent_seeds(self):
        for seed in ([[9, True], False], [[21, True], False], [[0, False], False]):
            spec = rule()
            spec["cases"] = [seed]
            spec["decision"]["exclude"] = [[[0, "==", 0]]]
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                plan(spec)

    def test_no_truncation(self):
        spec = rule()
        del spec["cases"]
        spec["decision"]["domains"][0] = list(range(33))
        with self.assertRaisesRegex(ValueError, "64 allowed"):
            plan(spec)
        spec["parameters"] = ["int"] * 3
        spec["decision"].update(domains=[list(range(17))]*3,
                                rules=[dict(when=[[0, ">", 0]], expected=True)])
        with self.assertRaisesRegex(ValueError, "4096"):
            plan(spec)

    def test_invalid_conditions_and_domains(self):
        for condition in ([True, "==", True], [0, "==", True], [2, "<", 2],
                          [0, "==", {"arg": 1}], [1, "<", True], [0, "eval", 1],
                          [0, "==", {"arg": 0}], [0, "==", {"arg": -1}]):
            spec = rule()
            spec["decision"]["exclude"] = [[condition]]
            with self.subTest(condition=condition), self.assertRaises(ValueError):
                plan(spec)
        for change in (dict(domains=[[0, 0], [True]]), dict(domains=[dict(min=1, max=0), [True]]),
                       dict(domains=[[], [True]]), dict(otherwise=0), dict(elsewhere=True)):
            spec = rule()
            spec["decision"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                plan(spec)


class DecisionReplay(unittest.TestCase):
    def setUp(self):
        self.runner = original.MutationChecks()
        self.runner.setUp()
        self.addCleanup(self.runner.doCleanups)
        self.h = self.runner.h
        self.rule = self.h.specs["A"]["strengthen"] = rule()
        self.out = self.h.out / "generated.py"

    def prepare(self, strong=False):
        source = "def rate(n, member):\n    if n < 10:\n        return member\n    return False\n"
        caller = "v = [app.rate(n, True) for n in (9, 10, 11)]"
        if strong:
            caller += "\nassert v == [True, False, False]"
        self.runner.prepare(source.replace("< 10", "< 8"), source, caller)

    def capture(self):
        return self.runner.capture(extra=("--strengthen", self.out))

    def test_preview_and_real_replay_agree(self):
        self.prepare()
        data = self.h.call("check", "--plan")["mutation_testing"]["case_generation"]["A"]
        proc = subprocess.run([sys.executable, "-B", Path(__file__).with_name("requirement_cases.py"),
                               "spec.json", "A"], cwd=self.h.root, capture_output=True, check=True)
        self.assertEqual(json.loads(proc.stdout), data)
        self.assertFalse(self.out.exists())
        pin = self.capture()
        audit = self.h.call("check", *pin, "--require-execution-coverage", "--require-mutations")
        self.assertEqual(audit["mutation_testing"]["mutants"][0]["checks"]["A"]["witnesses"], [[10, True]])
        self.assertTrue(self.out.exists())
        record = json.loads(pin[1].read_bytes())["A"]["execution"]
        self.assertEqual(record["mutation_testing"]["repair"]["cases"], self.rule["cases"] + data["missing"])
        self.assertIn("case_tool", record["inputs"])
        self.rule["decision"]["domains"][0]["max"] = 21
        self.h.call("check", *pin, code=1)

    def test_rule_gap_blocks_before_capture(self):
        self.prepare()
        del self.rule["decision"]["otherwise"]
        self.assertIn(b"Missing expected", self.h.call("check", "--plan", code=2))
        self.runner.capture(extra=("--strengthen", self.out), code=2)
        self.assertFalse(self.out.exists())

    def test_missing_control_rejected_after_original_kill(self):
        self.prepare(strong=True)
        pin = self.capture()
        self.assertFalse(self.out.exists())
        self.assertTrue(self.h.call("check", *pin)["complete"])
        rows = json.loads(pin[1].read_bytes())
        record = rows["A"]["execution"]
        data = record["mutation_testing"]
        del data["repair"]
        data["binding"] = mutation.seal(record, data)
        raw = json.dumps(rows).encode()
        pin[1].write_bytes(raw)
        self.h.call("check", *pin[:-1], mutation.digest(raw), code=1)

    def test_wrong_behavior_outside_existing_cases_blocks_even_after_kill(self):
        self.prepare(strong=True)
        self.rule["decision"]["rules"].append(dict(when=[[0, "==", 20]], expected=True))
        self.h.specs["B"] = self.h.spec("both", depends_on=["A"])
        pin = self.capture()
        report = self.h.call("check", *pin, code=1)
        self.assertEqual(report["mutation_testing"]["case_generation"]["A"]["controls"], "failed")
        self.assertFalse(self.h.call("check", *pin, "--before", "B", code=1)["ready"])
        self.assertFalse(self.out.exists())
