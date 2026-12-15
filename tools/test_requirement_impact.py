"""Cross-document policy comparisons, revision impact, and execution binding."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check_evidence
import requirement_impact as impact
import requirement_text as source
import test_requirement_text as integration


A = "수량은 0부터 20까지다.\n수량이 10 미만이면 허용한다.\n그 외에는 거부한다."
B = "Count ranges from 0 to 20.\nIf Count is at least 10, return false.\nOtherwise, return true."


class CrossReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.binding = dict(path="a.txt", arguments=["수량"], references=[dict(path="b.md", arguments=["Count"])])
        self.policy = dict(requirement_text=self.binding, strengthen=dict(parameters=["int"], returns="bool"))
        self.specs = dict(A=self.policy, D=dict(depends_on=["A"], review_targets=dict(designs=["flow.md"])),
                          T=dict(depends_on=["D"], review_targets=dict(tests=["test_rate.py"])),
                          I=dict(requirement_text=dict(path="c.txt", arguments=["Count"]),
                                 strengthen=dict(parameters=["int"], returns="bool")))
        for name, content in (("a.txt", A), ("b.md", B), ("c.txt", B)):
            self.write(name, content)

    def write(self, name, content):
        (self.root/name).write_text(content, encoding="utf8")

    def review(self, other=B):
        self.write("b.md", other)
        return source.preflight(self.root, self.policy, check_evidence.document)

    def cli(self, code, *args):
        self.write("spec.json", json.dumps(self.specs))
        proc = subprocess.run([sys.executable, "-B", impact.__file__, "spec.json", *args],
                              cwd=self.root, capture_output=True, timeout=30)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout) if code != 2 else proc.stderr

    def test_equivalent_rewrite_and_conflict_with_fallback(self):
        self.assertEqual(self.review()["status"], "ready")
        item, = self.review(B.replace("at least", "greater than"))["issues"]
        self.assertEqual(item["inputs"], {"수량": 10})
        self.assertEqual(item["outcomes"], [{"result": False}, {"result": True}])
        self.assertEqual([(r["path"], r["line"]) for r in item["locations"]], [("a.txt", 3), ("b.md", 3)])

    def test_reference_only_boundary_and_priority(self):
        item, = self.review(B+"\nExcept when Count is 17, return true.")["issues"]
        self.assertEqual(item["arguments"], [17])
        self.assertEqual(item["clauses"], ["otherwise", "exceptions/0"])
        gap, = self.review(B+"\nExclude when Count is 13.")["issues"]
        self.assertEqual(gap["outcomes"][1]["status"], "excluded")
        domain, = self.review(B.replace("20.", "21."))["issues"]
        self.assertEqual(domain["arguments"], [21])
        self.assertEqual(domain["clauses"][0], "domains/0")

    def test_combined_partitions_preserve_order(self):
        decl = "\n".join(f"{x} ranges from 0 to 10." for x in "xyz")
        self.binding.update(arguments=list("xyz"), references=[dict(path="b.md", arguments=list("xyz"))])
        self.policy["strengthen"]["parameters"] = ["int"] * 3
        self.write("a.txt", decl+"\nIf x is 0, return false.\nOtherwise, return false.")
        item, = self.review(decl+"\nIf x > 0 and x < y and y < z and z < 10, return true.\nOtherwise, return false.")["issues"]
        self.assertEqual(item["arguments"], [1, 2, 3])

    def test_multiple_references_and_invalid_source(self):
        self.binding["references"].append(dict(path="c.txt", arguments=["Count"]))
        item, = self.review(B+"\nUsually allow it.")["issues"]
        self.assertEqual((item["path"], item["kind"]), ("b.md", "ambiguous"))
        self.write("c.txt", B.replace("at least", "greater than"))
        self.assertEqual(self.review()["issues"][0]["locations"][1]["path"], "c.txt")

    def test_bad_reference_declarations(self):
        for invalid in ([], "a.txt", [None], [dict(path="a.txt", arguments=["수량"])],
                        [dict(path="../b.md", arguments=["Count"])], [dict(path="b.md", arguments=[])],
                        [dict(path="b.md", arguments=["Count"], references=[])]):
            self.binding["references"] = invalid
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.review()

    def test_changed_policy_and_transitive_impact(self):
        self.cli(0, "--save", "old.json")
        self.assertEqual(self.cli(0, "--baseline", "old.json")["impact"]["direct"], {})
        self.write("b.md", B.replace("10", "11"))
        bad = self.cli(1, "--baseline", "old.json")
        self.assertEqual(set(bad["blocked"]), {"A", "D", "T"})
        self.assertEqual(bad["blocked"]["T"]["waiting_for"], ["D"])
        self.assertEqual(bad["impact"]["direct"]["A"]["documents"], {"b.md": "modified"})
        self.write("a.txt", A.replace("10", "11"))
        result = self.cli(0, "--baseline", "old.json")["impact"]
        self.assertEqual(result["recheck"], ["A", "D", "T"])
        self.assertEqual(result["unaffected"], ["I"])
        self.assertEqual(result["affected"]["T"]["after"],
                         dict(chains=[["A", "D", "T"]], artifacts=dict(tests=["test_rate.py"])))
        self.assertEqual(result["affected"]["D"]["before"]["artifacts"]["designs"], ["flow.md"])
        self.assertEqual(result["direct"]["A"]["policy"]["examples"][0]["arguments"], [10])

    def test_removed_requirement_and_rewired_consumers(self):
        self.cli(0, "--save", "old.json")
        del self.specs["A"]
        self.specs["D"]["depends_on"] = ["I"]
        result = self.cli(0, "--baseline", "old.json")["impact"]
        self.assertEqual(result["direct"]["A"]["change"], "removed")
        self.assertIn(["A", "D", "T"], result["affected"]["T"]["before"]["chains"])
        self.assertEqual(result["recheck"], ["D", "T"])
        self.specs = {}
        self.assertEqual(len(self.cli(1, "--baseline", "old.json")["impact"]["direct"]), 4)

    def test_source_only_edit_and_unavailable_document(self):
        self.cli(0, "--save", "old.json")
        self.write("b.md", B+"\n")
        result = self.cli(0, "--baseline", "old.json")["impact"]
        self.assertEqual(result["direct"]["A"]["policy"]["status"], "unchanged")
        self.assertEqual(result["recheck"], ["A", "D", "T"])
        self.binding["references"][0]["path"] = "missing.txt"
        bad = self.cli(1, "--save", "blocked.json")
        self.assertNotIn("I", bad["blocked"])
        self.assertFalse((self.root/"blocked.json").exists())
        missing = self.cli(1, "--baseline", "old.json")["impact"]
        self.assertEqual(set(missing["direct"]["A"]["documents"].values()), {"unverified"})

    def test_invalid_graph_and_baseline(self):
        self.cli(0, "--save", "old.json")
        self.cli(2, "--save", "old.json")
        data = json.loads((self.root/"old.json").read_bytes())
        del data["checks"]["T"]
        self.write("old.json", json.dumps(data))
        self.cli(2, "--baseline", "old.json")
        for parents in [["missing"], ["T"], ["I", "I"]]:
            self.specs["A"]["depends_on"] = parents
            self.cli(2)

    def test_shared_source_changed(self):
        self.specs["I"]["requirement_text"]["path"] = "b.md"
        old = impact.inspect(self.root, self.specs)[0]
        self.write("b.md", B+"\n")
        new = impact.inspect(self.root, self.specs)[0]
        self.assertEqual(set(impact.impact(old, new)["direct"]), {"A", "I"})

    def test_capture_rechecks_every_reference(self):
        h = integration.SourceGate()
        h.setUp()
        self.addCleanup(h.doCleanups)
        h.spec["requirement_text"]["references"] = [dict(path="design.txt", arguments=["Count", "Member", "Tier"])]
        h.h.write("design.txt", integration.ENGLISH)
        plan = h.h.call("check", "--plan", "--require-source")
        self.assertIn("design.txt", plan["coverage"]["evidence"])
        pin = h.runner.capture(extra=("--strengthen", h.path))
        self.assertTrue(h.h.call("check", *pin, "--require-source")["complete"])
        bound = copy.deepcopy(h.spec)
        source.bind(h.h.root, bound, check_evidence.document)
        h.h.write("design.txt", integration.ENGLISH+"\n")
        with self.assertRaisesRegex(ValueError, "design.txt"):
            check_evidence.run_inputs(h.h.root, "A", bound, {})
        self.assertIn("A", h.h.call("check", *pin, code=1)["issues"])
        h.h.write("design.txt", integration.ENGLISH.replace("less than", "at most"))
        self.assertIn(b"design.txt", h.h.call("check", "--plan", code=2))
        h.runner.capture(extra=("--strengthen", h.path), code=2)
