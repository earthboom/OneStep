"""Adversarial discovery checks at the impact CLI boundary."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import requirement_discovery as discovery
import requirement_impact as impact


POLICY = "Count ranges from 0 to 20.\nIf Count is less than 10, return true.\nOtherwise, return false."


class Discovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.specs = dict(A=dict(requirement_text=dict(path="policy.txt", arguments=["Count"]),
                                 strengthen=dict(parameters=["int"], returns="bool")))
        self.write("policy.txt", POLICY)

    def write(self, name, body):
        p = self.root/name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_text(body, encoding="utf8")

    def run_cli(self, expected, *options):
        self.write("spec.json", json.dumps(self.specs))
        p = subprocess.run([sys.executable, "-B", impact.__file__, "spec.json", *options],
                           cwd=self.root, capture_output=True, timeout=25)
        self.assertEqual(p.returncode, expected, (p.stdout[:800], p.stderr))
        return json.loads(p.stdout) if expected != 2 else p.stderr

    def scan(self, code=1, *options):
        return self.run_cli(code, "--discover", *options)["discovery"]

    def test_unregistered_rule_and_contradiction(self):
        self.write("copy.md", POLICY.replace("10", "11"))
        self.assertTrue(self.run_cli(0)["ready"])
        item, = self.scan(1, "--save", "baseline.json")["candidates"]
        self.assertFalse((self.root/"baseline.json").exists())
        self.assertEqual(item["comparison"], "disagrees")
        self.assertEqual(item["witness"]["inputs"], {"Count": 10})
        self.assertEqual(item["witness"]["candidate_line"], 2)
        self.write("copy.md", POLICY)
        self.assertEqual(self.scan()["candidates"][0]["comparison"], "agrees")
        self.specs["A"]["requirement_text"]["references"] = [dict(path="copy.md", arguments=["Count"])]
        self.assertTrue(self.scan(0)["clear"])

    def test_changed_during_scan(self):
        nodes = impact.inspect(self.root, self.specs)[0]
        self.write("policy.txt", POLICY+"\n")
        result = discovery.scan(self.root, self.specs, nodes, {})
        self.assertFalse(result["clear"])
        self.assertIn("changed", result["gaps"][0]["problem"])

    def test_orphan_and_partial_policy(self):
        self.write("extra.txt", "If Count is 8, return false.")
        self.write("other.txt", "수량이 10 미만이면 허용한다.")
        r = self.scan()
        self.assertEqual([c["kind"] for c in r["candidates"]], ["requirement", "unassigned"])
        self.assertEqual(r["candidates"][0]["comparison"], "partial")
        self.specs = {}
        self.assertEqual(len(self.scan()["candidates"]), 3)

    def test_import_path_through_unowned_code_and_test(self):
        self.specs["A"]["targets"] = ["pkg/gate.py"]
        self.specs["B"] = dict(review_targets=dict(tests=["test_gate.py"]))
        self.specs["C"] = dict(depends_on=["B"])
        self.write("pkg/gate.py", "raise AssertionError('must never import')")
        self.write("pkg/service.py", "from .gate import allow as permitted")
        self.write("test_gate.py", "import pkg.service as s")
        self.write("unrelated.py", "# import pkg.gate\ns='import pkg.gate'")
        result = self.scan()
        d, = [c for c in result["candidates"] if c["kind"] == "dependency"]
        self.assertEqual((d["check"], d["depends_on"], d["cycle"]), ("B", "A", False))
        self.assertEqual([e["path"] for e in d["evidence"]], ["pkg/service.py", "test_gate.py"])
        self.assertEqual(set(result["review_checks"]), {"A", "B", "C"})
        self.assertEqual({c["path"] for c in result["candidates"] if "path" in c}, {"pkg/service.py"})
        self.specs["B"]["depends_on"] = ["A"]
        self.specs["B"]["targets"] = ["pkg/service.py"]
        self.assertTrue(self.scan(0)["clear"])

    def test_false_positive_review_expires_with_source(self):
        self.write("other.py", "def send(count):\n    return count < 10\n")
        self.write("test_send.py", "from other import send")
        self.write("retry.py", "def send(retries):\n    return retries < 10")
        item, = self.scan()["candidates"]
        self.assertEqual((item["kind"], item["function"], item["line"]), ("implementation", "send", 2))
        self.assertEqual(item["evidence"][0]["path"], "test_send.py")
        self.write("review.json", json.dumps({item["id"]: "Separate email limit"}))
        self.assertTrue(self.scan(0, "--dismissals", "review.json")["clear"])
        self.write("other.py", "# changed\n" + (self.root/"other.py").read_text())
        r = self.scan(1, "--dismissals", "review.json")
        self.assertEqual(r["stale_dismissals"], [item["id"]])
        self.assertNotEqual(r["candidates"][0]["id"], item["id"])

    def test_cpp_and_csharp_only_local_evidence(self):
        self.specs["A"]["targets"] = ["inc/limit.h", "Rate.cs"]
        self.write("inc/limit.h", "#pragma once")
        self.write("Rate.cs", "class Rate {}")
        self.write("test.cpp", '// #include "inc/limit.h"\n#include "inc/limit.h"')
        self.write("Test.cs", "class T { Rate x; }")
        self.write("unrelated.cs", '/* Rate */ string x = "Rate";')
        r = self.scan()
        self.assertEqual({c["path"] for c in r["candidates"]}, {"test.cpp", "Test.cs"})
        self.assertEqual({c["evidence"][0]["reason"] for c in r["candidates"]}, {"include", "csharp_type"})

    def test_document_link_and_cycle(self):
        self.specs["A"]["depends_on"] = ["B"]
        self.specs["B"] = dict(review_targets=dict(designs=["docs/flow.md"]))
        self.write("docs/flow.md", "[original](../policy.txt#limits)")
        self.write("docs/ignore.md", "[external](https://example.org/policy.txt)")
        item, = self.scan()["candidates"]
        self.assertTrue(item["cycle"])
        self.assertEqual(item["evidence"][0]["line"], 1)

    def test_candidate_cycle_and_unstructured_obligations(self):
        self.specs["A"]["targets"] = ["a.py"]
        self.specs["B"] = dict(targets=["b.py"])
        self.write("a.py", "import b")
        self.write("b.py", "import a")
        self.write("notes.md", "만료일을 표시해야 한다.\nInvoices must include tax.")
        r = self.scan()
        self.assertEqual([c["cycle"] for c in r["candidates"] if c["kind"] == "dependency"], [True, True])
        self.assertEqual([c["line"] for c in r["candidates"] if c.get("reason") == "obligation"], [1, 2])

    def test_boundaries_and_failures(self):
        self.write("unused.kr.md", POLICY)
        self.write("nested/.git/file.md", POLICY)
        self.write("node_modules/vendor.py", "invalid code!")
        self.assertEqual(self.scan(0)["scanned"], 1)
        self.write("nested/broken.py", "def broken(")
        self.write("oversize.txt", "a"*262145)
        r = self.scan()
        self.assertFalse(r["complete"])
        self.assertEqual({g["path"] for g in r["gaps"]}, {"nested/broken.py", "oversize.txt"})
        with patch.object(discovery, "MAX_FILES", 1):
            gaps = []
            discovery.inventory(self.root, gaps)
            self.assertTrue(any("limit" in g["problem"] for g in gaps))

    def test_korean_bullet_and_literal_types(self):
        self.write("policy.txt", "수량은 0부터 20까지다.\n수량이 10 미만이면 허용한다.\n그 외에는 거부한다.")
        self.specs["A"]["requirement_text"]["arguments"] = ["수량"]
        self.write("extra.md", "# 예외\n- 수량이 10이면 거부한다.")
        self.write("other.py", "def send(수량):\n    return 수량 < 10.0")
        item, = self.scan()["candidates"]
        self.assertEqual((item["kind"], item["line"]), ("requirement", 2))

    def test_untrusted_links_excluded(self):
        target = self.root/"linked.md"
        try:
            target.symlink_to(self.root/"policy.txt")
        except OSError:
            # Windows can restrict link creation. Exercise the same exclusion without reading the target.
            self.write("linked.md", POLICY)
            real = Path.is_symlink
            with patch.object(Path, "is_symlink", lambda p: p == target or real(p)):
                gaps = []
                files, _ = discovery.inventory(self.root, gaps)
                self.assertNotIn("linked.md", files)
                self.assertEqual(gaps[0]["path"], "linked.md")
        else:
            self.assertEqual(self.scan()["gaps"][0]["path"], "linked.md")

    def test_no_mutation_or_false_pass_from_existing_baseline(self):
        self.run_cli(0, "--save", "old.json")
        self.write("test.md", "[original](policy.txt)")
        r = self.run_cli(1, "--baseline", "old.json", "--discover")
        self.assertFalse(r["ready"])
        self.assertEqual(r["impact"]["recheck"], [])
        self.assertEqual(r["discovery"]["review_checks"], ["A"])
        self.assertEqual(json.loads((self.root/"spec.json").read_bytes()), self.specs)
        self.write("review.json", '{"arbitrary":" "}')
        self.run_cli(2, "--discover", "--dismissals", "review.json")
