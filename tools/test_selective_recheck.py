"""Selective replay must agree with full runs and never treat planning as a pass."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import selective_recheck as target


class SelectiveReplay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.specs = dict(limit=dict(requirement_text=dict(path="policy.txt", arguments=["Count"]),
                                     strengthen=dict(parameters=["int"], returns="bool"), targets=["limits.py"]),
                          checkout=dict(run=["checks.py"], expected="ok"),
                          end=dict(depends_on=["checkout"], run=["end.py"], expected="done"),
                          other=dict(run=["other.py"], expected="other"))
        self.write("policy.txt", "Count ranges from 0 to 20.\nIf Count is less than 10, return true.\nOtherwise, return false.")
        self.write("limits.py", "def allowed(n):\n    return n < 10\n")
        self.write("adapter.py", "from limits import allowed\ndef check(n):\n    return allowed(n)")
        self.write("checks.py", "from adapter import check\nassert check(9) and not check(10)\nprint('ok')")
        self.write("end.py", "print('done')")
        self.write("other.py", "print('other')")

    def write(self, name, body):
        (self.root/name).write_text(body, encoding="utf8")

    def cli(self, *args, code=0, env=None):
        self.write("review.json", json.dumps(self.specs))
        p = subprocess.run([sys.executable, "-B", target.__file__, "review.json", *args],
                           env=env, cwd=self.root, capture_output=True, timeout=45)
        self.assertEqual(p.returncode, code, (p.stderr, p.stdout[:600]))
        return p.stderr if code == 2 else json.loads(p.stdout)

    def replay(self, name, *args, code=0):
        plan = self.cli(*args)
        self.assertNotIn("passed", plan)
        r = self.cli(*args, "--execute", plan["plan"], "--out", name, code=code)
        self.assertEqual((self.root/name).exists(), not code)
        if not code:
            self.assertEqual(r["sha256"], hashlib.sha256((self.root/name).read_bytes()).hexdigest())
        return r

    def prime(self):
        r = self.replay("base.json")
        self.assertEqual((r["trials"], r["mutations"]), (6, 2))
        return ["--baseline", "base.json", "--trusted", r["sha256"]]

    def test_identical_reuse_retains_real_receipts(self):
        flags = self.prime()
        r = self.replay("next.json", *flags)
        self.assertEqual(r["trials"], 0)
        self.assertEqual(set(r["reused"]), {"other", "checkout", "end"})
        old, new = [json.loads((self.root/name).read_bytes()) for name in ("base.json", "next.json")]
        self.assertEqual(old["results"], new["results"])
        self.assertEqual(old["inputs"]["checks"]["checkout"]["depends_on"], ["limit"])
        self.assertEqual(self.replay("forced.json", *flags, "--full")["trials"], 6)

    def test_intermediate_and_unrelated_changes(self):
        flags = self.prime()
        self.write("adapter.py", "from limits import allowed\ndef check(n):\n    return bool(allowed(n))")
        r = self.replay("a.json", *flags)
        self.assertEqual(r["executed"], ["checkout", "end"])
        self.assertEqual(r["reused"], ["other"])
        self.write("other.py", "print('other')\n")
        r = self.replay("b.json", "--baseline", "a.json", "--trusted", r["sha256"])
        self.assertEqual(r["executed"], ["other"])
        self.assertEqual(r["trials"], 1)

    def test_failure_blocks_descendants_and_retains_independent_check(self):
        flags = self.prime()
        self.write("limits.py", "def allowed(n):\n    return n <= 10\n")
        a = self.replay("a.json", *flags, code=1)
        b = self.replay("b.json", *flags, "--full", code=1)
        self.assertEqual(a["failed"], {"checkout": "baseline_failed"})
        self.assertEqual(a["waiting"], {"end": ["checkout"]})
        self.assertEqual(a["failed"], b["failed"])
        self.assertEqual(a["waiting"], b["waiting"])
        self.assertEqual(a["reused"], ["other"])

    def test_removed_edge_and_deleted_check(self):
        flags = self.prime()
        self.write("checks.py", "print('ok')")
        self.write("adapter.py", "")
        del self.specs["other"]
        plan = self.cli(*flags)
        self.assertEqual(plan["retired_links"], {"checkout": ["limit"]})
        self.assertEqual(plan["removed"], ["other"])
        self.assertEqual(plan["execute"], ["checkout", "end"])

    def test_untrusted_edited_and_missing_proof(self):
        flags = self.prime()
        self.assertEqual(self.cli(*flags[:2])["fallback"], "unpinned")
        data = json.loads((self.root/"base.json").read_bytes())
        del data["results"]["checkout"]
        self.write("base.json", json.dumps(data))
        self.assertIn(b"trusted", self.cli(*flags, code=2))
        flags[-1] = hashlib.sha256((self.root/"base.json").read_bytes()).hexdigest()
        p = self.cli(*flags)
        self.assertEqual(p["execute"], ["checkout","end"])
        self.assertEqual(p["reasons"]["checkout"], "missing_evidence")

    def test_stale_plan_and_changed_environment(self):
        flags = self.prime()
        p = self.cli(*flags)
        self.assertEqual(self.cli(*flags, env=dict(os.environ, CODEX_TOOL_CALL_ID="new"))["plan"], p["plan"])
        self.assertEqual(self.cli(*flags, env=dict(os.environ, EXAMPLE_RUNTIME="new"))["fallback"], "context")
        self.assertEqual(self.cli(*flags, "--context", "new-sdk")["fallback"], "context")
        self.write("other.py", "print('changed')")
        self.assertIn(b"Stale plan", self.cli(*flags, "--execute", p["plan"], "--out", "no.json", code=2))
        self.assertFalse((self.root/"no.json").exists())

    def test_unknown_changes_expand_and_unreviewed_rules_stop(self):
        flags = self.prime()
        self.write("unknown.py", "VALUE=1")
        p = self.cli(*flags)
        self.assertEqual((p["fallback"], p["reuse"]), ("unowned", []))
        self.write("missing.txt", "If Count is 10, return true.")
        self.assertIn(b"unresolved", self.cli(*flags, code=2))

    def test_source_edit_and_extra_authorized_target(self):
        self.specs["checkout"]["targets"] = ["data.txt"]
        self.write("data.txt", "static fixture")
        r = self.replay("extra.json")
        self.assertEqual(r["trials"], 7)
        self.write("policy.txt", (self.root/"policy.txt").read_text()+"\n")
        p = self.cli("--baseline", "extra.json", "--trusted", r["sha256"])
        self.assertEqual(p["execute"], ["checkout", "end"])

    def test_no_downgrade_of_specialized_checks(self):
        for field in ["control", "mutations", "children", "tasks", "proof", "when"]:
            with self.subTest(field=field):
                self.specs["other"][field] = "proof.json" if field == "proof" else {}
                self.assertIn(b"regular evidence", self.cli(code=2))
                del self.specs["other"][field]

    def test_plan_does_not_run_or_overwrite(self):
        self.write("other.py", "raise RuntimeError('stop')")
        p = self.cli()
        self.write("existing.json", "keep")
        self.cli("--execute", p["plan"], "--out", "existing.json", code=2)
        self.assertEqual((self.root/"existing.json").read_text(), "keep")
        r = self.replay("fail.json", code=1)
        self.assertEqual(r["failed"], {"other": "runtime_error"})
        self.assertIn("end", r["executed"])

    def test_changed_during_execution_cannot_publish(self):
        path = self.root/"limits.py"
        self.write("other.py", f"from pathlib import Path\nPath({str(path)!r}).write_text('#changed')\nprint('other')")
        plan = self.cli()
        err = self.cli("--execute", plan["plan"], "--out", "stale.json", code=2)
        self.assertFalse((self.root/"stale.json").exists())
        self.assertTrue(b"changed" in err or b"unresolved" in err)

    @unittest.skipUnless(os.name == "nt", "Requires Windows")
    def test_csharp_no_recompile_and_source_drift(self):
        compiler = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
        if not compiler.is_file():
            self.skipTest("Missing csc.exe")
        for n in ["adapter.py", "checks.py", "limits.py"]:
            self.write(n, "")
        self.specs["limit"]["targets"] = ["Limit.cs"]
        self.specs["checkout"] = dict(run=["main.exe"], build=["csc.exe","Limit.cs","Caller.cs"],
                                      expected="ok", targets=["Caller.cs"])
        self.write("Caller.cs", 'class App { static void Main(){ System.Console.WriteLine(Limit.Test(10)?"bad":"ok"); } }')
        self.write("Limit.cs", "class Limit { public static bool Test(int n) { return n < 10; } }")
        args = ["--compiler", str(compiler), "--context", "framework v4"]
        base = self.replay("cs.json", *args)
        self.assertGreaterEqual(base["builds"], 4)
        args.extend(["--baseline", "cs.json", "--trusted", base["sha256"]])
        self.assertEqual(self.replay("next.json", *args)["builds"], 0)
        self.write("Limit.cs", "class Limit { public static bool Test(int n) { return n <= 10; } }")
        self.assertEqual(self.replay("bad.json", *args, code=1)["failed"], {"checkout":"baseline_failed"})
