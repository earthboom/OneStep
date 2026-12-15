"""Live promotion controls using real staged checks, status codes and baseline reconciliation."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import dependency_confirmation as confirm
import requirement_discovery
import requirement_impact as impact

CSC = Path(os.environ.get("WINDIR", "C:/Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
CL = shutil.which("cl.exe")


class Confirmation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.specs = dict(consumer=dict(run=["test.py"], expected="ok"),
                          provider=dict(targets=["lib.py"], requirement_text=dict(path="policy.txt", arguments=["n"]),
                                        strengthen=dict(parameters=["int"], returns="bool")))
        self.write("policy.txt", "n ranges from 0 to 20.\nIf n is less than 10, return true.\nOtherwise, return false.")
        self.write("lib.py", "def allow(n):\n    return n < 10\n")
        self.write("test.py", "from lib import allow\nassert not allow(10)\nprint('ok')")

    def write(self, name, body):
        (self.root/name).write_text(body, encoding="utf8")

    def cli(self, code, *args):
        self.write("spec.json", json.dumps(self.specs))
        p = subprocess.run([sys.executable, "-B", impact.__file__, "spec.json", "--discover", *args],
                           cwd=self.root, capture_output=True, timeout=60)
        self.assertEqual(p.returncode, code, (p.stderr, p.stdout[:950]))
        return json.loads(p.stdout) if code != 2 else p.stderr

    def candidate(self):
        d = self.cli(1)["discovery"]
        self.assertNotIn("confirmations", d)
        edge, = [item for item in d["candidates"] if item["kind"] == "dependency"]
        return edge["id"]

    def test_promote_live_chain_replay_and_invalidate(self):
        self.write("adapter.py", "from lib import allow\ndef invoke(n):\n    return allow(n)")
        self.write("test.py", "from adapter import invoke\nassert not invoke(10)\nprint('ok')")
        token = self.candidate()
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        result = self.cli(0, "--confirm", token, "--save", "old.json")
        confirmation, = result["discovery"]["confirmations"]
        self.assertEqual(confirmation["chain"], ["lib.py", "adapter.py", "test.py"])
        self.assertEqual(confirmation["status"], "confirmed")
        self.assertEqual(result["checks"], ["provider", "consumer"])
        self.assertEqual(result["dependencies"]["consumer"], ["provider"])
        self.assertEqual(result["discovery"]["review_checks"], [])
        self.assertEqual({n: (self.root/n).read_bytes() for n in before}, before)
        self.assertEqual(set(impact.baseline(self.root/"old.json")["consumer"]["verified_dependencies"]), {token})
        saved = json.loads((self.root/"old.json").read_bytes())
        self.assertEqual(saved["confirmations"], [confirmation])
        saved["confirmations"][0]["trials"][0]["result"] = "forged"
        self.write("edited.json", json.dumps(saved))
        self.cli(2, "--baseline", "edited.json")
        again = self.cli(0, "--confirm", token, "--baseline", "old.json")
        self.assertEqual(again["impact"]["recheck"], [])
        self.assertNotEqual(again["discovery"]["confirmations"][0]["receipt"], confirmation["receipt"])
        self.write("lib.py", "def allow(n):\n    return n < 9\n")
        self.assertIn(b"stale", self.cli(2, "--confirm", token))
        changed = self.cli(1, "--baseline", "old.json")
        self.assertIn("consumer", changed["impact"]["recheck"])

    def test_output_mismatch(self):
        self.specs["consumer"]["expected"] = "False"
        self.write("test.py", "from lib import allow\nprint(allow(10))")
        r = self.cli(0, "--confirm", self.candidate())
        self.assertEqual(r["discovery"]["confirmations"][0]["reason"], "mismatch")

    def pending(self, reason):
        result = self.cli(1, "--confirm", self.candidate(), "--save", "never.json")
        trial, = result["discovery"]["confirmations"]
        self.assertEqual((trial["status"], trial["reason"]), ("pending", reason))
        self.assertFalse((self.root/"never.json").exists())
        self.assertFalse(result["dependencies"]["consumer"])
        return trial

    def test_unused_import_and_ignored_return(self):
        self.write("test.py", "from lib import allow\nprint('ok')")
        self.pending("missing_or_mixed_call_path")
        self.write("test.py", "from lib import allow\nallow(10)\nprint('ok')")
        self.pending("no_detected_change")

    def test_same_site_called_outside_candidate_chain(self):
        self.write("adapter.py", "from lib import allow\ndef invoke():\n    allow(10)")
        self.write("test.py", "from adapter import invoke\ninvoke()\nassert not __import__('lib').allow(10)\nprint('ok')")
        self.pending("missing_or_mixed_call_path")

    def test_broken_control_and_crash_not_a_detection(self):
        self.write("test.py", "from lib import allow\nassert allow(10)\nprint('ok')")
        self.assertEqual(len(self.pending("baseline_failed")["trials"]), 1)
        self.write("test.py", "from lib import allow\nif allow(10): raise RuntimeError()\nprint('ok')")
        self.pending("invalid_mutation_run")

    def test_staging_writes_and_disabled_trace(self):
        self.write("test.py", "import sys\nfrom lib import allow\nsys.settrace(None)\nprint('ok')")
        self.pending("baseline_failed")
        self.write("test.py", "from lib import allow\nopen('lib.py','w').close()\nprint('ok')")
        self.pending("baseline_failed")
        self.assertIn("return n < 10", (self.root/"lib.py").read_text())

    def test_cycle_and_conflicting_unassigned_revision(self):
        self.specs["provider"]["depends_on"] = ["consumer"]
        self.assertIn(b"cycle", self.cli(2, "--confirm", self.candidate()))
        del self.specs["provider"]["depends_on"]
        self.write("other.txt", "If n is 10, return true.")
        self.assertIn(b"requirements", self.cli(2, "--confirm", self.candidate()))

    def test_unverified_prerequisite_blocks_direct_replay(self):
        self.specs["upstream"] = dict(proof="result.json")
        self.specs["consumer"]["depends_on"] = ["upstream"]
        self.assertIn(b"prerequisites", self.cli(2, "--confirm", self.candidate()))

    def test_pending_other_consumer_keeps_baseline_closed(self):
        self.write("other.py", "import lib")
        r = self.cli(1, "--confirm", self.candidate(), "--save", "x.json")
        self.assertEqual(r["dependencies"]["consumer"], ["provider"])
        self.assertEqual(r["discovery"]["candidates"][0]["path"], "other.py")
        self.assertFalse((self.root/"x.json").exists())

    def test_unstable_replay_or_control(self):
        for results, reason in [(("match","mismatch","match"), "unstable_mutation"),
                                (("match","mismatch","mismatch","mismatch"), "unstable_control")]:
            samples = [dict(result=v, run=str(i), hits=dict(matched=[2], outside=[]),
                            output=v, tool="trusted") for i, v in enumerate(results)]
            nodes = impact.inspect(self.root, self.specs)[0]
            scan = requirement_discovery.scan(self.root, self.specs, nodes, {})
            with patch.object(confirm.mutation, "trial", side_effect=samples):
                confirm.promote(self.root, self.specs, nodes, scan, [scan["candidates"][0]["id"]], None, {})
            self.assertEqual(scan["confirmations"][0]["reason"], reason)
            self.assertFalse(nodes["consumer"]["depends_on"])

    def compiled(self, provider, caller, compiler, files, sources):
        # Isolate the compiled fixture from the Python test pair.
        self.root = self.root/"compiled"
        self.root.mkdir()
        shutil.copyfile(self.root.parent/"policy.txt", self.root/"policy.txt")
        for name, body in files.items():
            self.write(name, body)
        self.specs["provider"]["targets"] = [provider]
        self.specs["consumer"].update(targets=[caller], run=["check.exe"],
                                      build=[Path(compiler).name.lower(), *sources])
        token = self.candidate()
        self.assertIn(b"compiler", self.cli(2, "--confirm", token))
        r = self.cli(0, "--confirm", token, "--compiler", compiler)
        proof, = r["discovery"]["confirmations"]
        self.assertEqual(proof["status"], "confirmed")
        self.assertTrue(all(t["image"] for t in proof["trials"]))
        self.assertFalse((self.root/"check.exe").exists())

    @unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Requires .NET Framework")
    def test_managed_image(self):
        self.compiled("Limit.cs", "Caller.cs", CSC, {
            "Limit.cs": "class Limit { public static bool Allow(int n) { return n < 10; } }",
            "Caller.cs": 'class Test { static void Main(){ System.Console.WriteLine(Limit.Allow(10) ? "bad" : "ok"); } }'
        }, ["Limit.cs", "Caller.cs"])

    @unittest.skipUnless(os.name == "nt" and CL, "Requires MSVC")
    def test_native_image(self):
        self.compiled("limit.h", "caller.cpp", CL, {
            "limit.h": "inline bool allow(int n) { return n < 10; }",
            "caller.cpp": '#include "limit.h"\n#include <cstdio>\nint main(){ puts(allow(10) ? "bad" : "ok"); }'
        }, ["caller.cpp"])
