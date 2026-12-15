"""Test structural change classification through the Git and pinned replay entry points."""
import json
import unittest

import semantic_risk as target
import test_change_evidence as git_fixture
import test_verification_learning as local_fixture
from requirement_readiness import digest


def delta(a, b, name="rules.py"):
    return target.compare(target.snapshot(name, a), target.snapshot(name, b))


class Signals(unittest.TestCase):
    def test_layout_limit_and_extra_predicate(self):
        original = "def allowed(n): return n < 10"
        self.assertEqual(delta(original, "# updated\ndef allowed(n):\n    return n<10")["kinds"], ["layout"])
        for result in ("n <= 10", "n < 9"):
            change = delta(original, "def allowed(n): return "+result)
            self.assertIn("boundary", change["kinds"])
        extra = delta(original, original+" and n >= 0")
        self.assertIn("added_boundary", extra["kinds"])
        self.assertNotIn("boundary", extra["kinds"])
        self.assertIn("removed_boundary", delta(original+" and n >= 0", original)["kinds"])
        self.assertIn("added_boundary", delta(original, original+" and n < 10")["kinds"])

    def test_classification_and_private_fingerprints(self):
        for a, b, kind in [
            ("def f(x): return x", "def f(x, y=1): return x", "interface"),
            ("if x: pass", "if not x: pass", "condition"),
            ("a = x + 1", "a = x - 1", "calculation"),
            ("def f(): return 1", "def f(): return 2", "result"),
            ("raise ValueError()", "raise TypeError()", "exception"),
            ("load()", "refresh()", "call"),
            ("if broken:", "a = 1", "unknown"),
        ]:
            self.assertIn(kind, delta(a, b)["kinds"])
        saved = target.snapshot("p.py", "def private_name(): return 'sensitive_text'")
        self.assertNotIn("private_name", json.dumps(saved))
        self.assertNotIn("sensitive_text", json.dumps(saved))

    def test_sites_require_the_same_scope_and_operand(self):
        before = "def a(x,y): return x < 1 and y < 2\ndef b(x): return x < 1"
        ids = [set(delta(before, after)["sites"]) for after in
               [before.replace("x < 1", "x <= 1", 1), before.replace("x < 1", "x < 9", 1),
                before.replace("y < 2", "y < 3"), before[:-1]+"2"]]
        self.assertTrue(ids[0] & ids[1])
        self.assertFalse(ids[0] & (ids[2] | ids[3]))

    def test_compiled_lexical_signals_are_conservative(self):
        for name in ("main.cpp", "lib.cs", "policy.ts"):
            change = delta("return n < 10;", "return n <= 10;", name)
            self.assertEqual(change["mode"], "tokens")
            self.assertIn("boundary", change["kinds"])
            self.assertEqual(change["sites"], [])
            self.assertNotIn("boundary", delta('log("x < 1");', 'log("x < 2");', name)["kinds"])
            self.assertIn("exception", delta("return;", "throw error;", name)["kinds"])

    def test_diamond_and_cap(self):
        nodes = dict(root=dict(policy=True), a=dict(depends_on=["root"]), b=dict(depends_on=["root"]),
                     c=dict(depends_on=["a", "b"]))
        reach = target.impact(nodes, list(nodes), set(nodes))
        self.assertEqual(reach["root"], (3, True))
        self.assertEqual(reach["c"], (0, True))
        row = dict(weight=3, exploration=dict(base_weight=3, delay_bonus=2.25, history_bonus=1.5))
        target.apply(row, {"rules.py": dict(kinds=["boundary"])}, reach["root"], True)
        self.assertEqual(row["weight"], 2.75*3)


class Integration(unittest.TestCase):
    def test_git_declared_spelling_cannot_hide_threshold(self):
        h = git_fixture.CodeEvidence()
        self.addCleanup(h.doCleanups)
        h.setUp()
        h.write("app.py", "def rule(n): return n < 10")
        h.commit()
        h.write("app.py", "def rule(n): return n <= 10")
        h.add("consumer", depends_on=["A"])
        report = h.call("--plan")
        a = report["plan"]["A"]
        self.assertEqual(a["level"], "expanded")
        self.assertIn("boundary", a["semantic"]["app.py"]["kinds"])
        self.assertEqual(a["impact"]["downstream"], 1)
        self.assertGreater(report["schedule"]["weights"]["A"], 3)

    def test_pinned_history_links_only_observed_recovery(self):
        h = local_fixture.History()
        self.addCleanup(h.doCleanups)
        h.setUp()
        project = h.h
        flags, _, good = h.train("good")
        project.write("limits.py", "def allowed(n):\n    return n <= 10\n")
        baseline = ["--baseline", "good.json", "--trusted", good["sha256"]]
        task = project.cli(*baseline)["schedule"]["tasks"]["checkout"]["semantic"]
        self.assertEqual(task["source"], "baseline")
        self.assertEqual(task["downstream"], 1)
        self.assertTrue(task["policy_linked"])
        self.assertFalse(task["similar_recovery"])
        flags, _, _ = h.train("failed", *flags, code=1)
        project.write("limits.py", "def allowed(n):\n    return n < 10\n")
        flags, data, _ = h.train("fixed", *flags)
        self.assertTrue(data["checks"]["checkout"]["sites"])
        project.write("limits.py", "def allowed(n):\n    return n < 9\n")
        plan = project.cli(*flags)
        task = plan["schedule"]["tasks"]["checkout"]["semantic"]
        self.assertTrue(task["similar_recovery"])
        self.assertEqual(task["source"], "learning")
        self.assertNotIn("semantic", project.cli(*flags, "--strategy", "explore")["schedule"]["tasks"]["checkout"])
        project.write("limits.py", "def allowed(n):\n    return n < 10 and n >= 0\n")
        self.assertFalse(project.cli(*flags)["schedule"]["tasks"]["checkout"]["semantic"]["similar_recovery"])

    def test_layout_still_rechecks_and_invalid_history_stops(self):
        h = local_fixture.History()
        self.addCleanup(h.doCleanups)
        h.setUp()
        _, data, good = h.train("good")
        h.h.write("limits.py", "# changed\ndef allowed(n): return n<10\n")
        plan = h.h.cli("--baseline", "good.json", "--trusted", good["sha256"])
        self.assertEqual(plan["execute"], ["checkout", "end"])
        self.assertEqual(plan["schedule"]["tasks"]["checkout"]["semantic"]["changes"]["limits.py"]["kinds"],
                         ["layout"])
        row = data["checks"]["checkout"]
        row["sites"] = {digest("bogus"): [digest("candidate")]}
        with self.assertRaises(ValueError):
            target.validate(row, lambda x: isinstance(x, str) and len(x) == 64)
