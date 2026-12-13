"""Exercise the opt-in regression loop through capture and trusted audit."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import unittest

import mutation_evidence as mutation
import test_mutation_evidence as original


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.runner = original.MutationChecks()
        self.runner.setUp()
        self.addCleanup(self.runner.doCleanups)
        self.h = self.runner.h
        self.spec = self.h.specs["A"]
        self.rule = self.spec["strengthen"] = dict(source="rate schedule", caller="test.py",
                                                   function="app.rate", ranges=[[0, 9, 1], [10, 20, 0]])
        self.out = self.h.out / "new test.py"
        self.args = ("--strengthen", self.out)
        self.source = "def rate(n):\n    if n < 10:\n        return 1\n    return 0\n"
        self.weak = "values = [app.rate(x) for x in (9,10,11)]"

    def prepare(self, caller=None):
        self.runner.prepare(self.source.replace("< 10", "< 8"), self.source, caller or self.weak)

    def capture(self):
        return self.runner.capture(extra=self.args)

    def test_export_detects_and_unblocks(self):
        self.prepare()
        self.h.specs["B"] = self.h.spec("both", depends_on=["A"])
        before = (self.h.root / "test.py").read_bytes()
        pin = self.capture()
        self.assertTrue(self.h.call("check", *pin, "--before", "B")["ready"])
        record = json.loads(pin[1].read_bytes())["A"]["execution"]
        report = record["mutation_testing"]["repair"]
        self.assertEqual(hashlib.sha256(self.out.read_bytes()).hexdigest(), report["sha256"])
        self.assertEqual((self.h.root / "test.py").read_bytes(), before)
        # Reuse the delivered standalone file in a separate test directory.
        for op, code in (("<", 0), ("<=", 1)):
            (self.h.out / "app.py").write_text(self.source.replace("<", op))
            r = subprocess.run([sys.executable, "-B", self.out], capture_output=True, timeout=10)
            self.assertEqual(r.returncode, code, r.stderr)
            self.assertEqual(r.stdout.count(b"0"), code)

    def test_gap_stays_open(self):
        self.prepare()
        self.rule["ranges"][1][0] = 11
        self.h.specs["B"] = self.h.spec("both", depends_on=["A"])
        pin = self.capture()
        self.assertFalse(self.h.call("check", *pin, "--before", "B", code=1)["ready"])
        audit = self.h.call("check", *pin, code=1)
        self.assertEqual(audit["mutation_testing"]["survived"], 1)
        self.assertFalse(self.out.exists())

    def test_conflicting_contract_blocks(self):
        self.prepare()
        self.rule["ranges"][0][2] = 5
        pin = self.capture()
        m = self.h.call("check", *pin, code=1)["mutation_testing"]
        self.assertEqual(m["inconclusive"], 1)
        self.assertEqual(m["mutants"][0]["checks"]["A"]["reason"], "regression_control_failed")
        self.assertFalse(self.out.exists())

    def test_existing_kill_skips_generation(self):
        self.prepare(self.weak + "\nassert values == [1,0,0]")
        pin = self.capture()
        self.assertNotIn("repair", json.loads(pin[1].read_bytes())["A"]["execution"]["mutation_testing"])
        self.assertEqual(self.h.call("check", *pin)["mutation_testing"]["killed"], 1)
        self.assertFalse(self.out.exists())

    def test_multiple_survivors(self):
        self.runner.prepare(self.source.replace("< 10", "< 8").replace("return 1", "return 5"),
                            self.source, self.weak)
        audit = self.h.call("check", *self.capture())
        report = audit["mutation_testing"]
        self.assertEqual(report["killed"], 2)
        self.assertEqual([m["checks"]["A"]["witnesses"] for m in report["mutants"]],
                         [[10], [0, 1, 4, 8, 9]])

    def test_authorization_and_no_overwrite(self):
        self.prepare()
        self.assertIn(b"--strengthen", self.runner.capture(code=2))
        self.out.write_bytes(b"keep")
        self.assertIn(b"--strengthen", self.runner.capture(extra=self.args, code=2))
        self.assertEqual(self.out.read_bytes(), b"keep")
        del self.spec["strengthen"]
        self.assertIn(b"--strengthen", self.runner.capture(extra=self.args, code=2))

    def test_bad_rules(self):
        self.prepare()
        for change in ({"source": " "}, {"function": "app.rate()"}, {"caller": "app.py"},
                       {"ranges": [[0, 1, True]]}, {"ranges": [[0, 4, 0], [4, 5, 1]]},
                       {"ranges": [[0, 2**31, 1]]}, {"ranges": []}):
            self.spec["strengthen"] = dict(self.rule, **change)
            self.h.call("check", "--plan", code=2)
        del self.spec["mutations"]
        self.spec["strengthen"] = self.rule
        self.h.call("check", "--plan", code=2)

    def test_resealed_changes_and_inconclusive_repeats(self):
        self.prepare()
        pin = self.capture()
        saved = pin[1].read_bytes()
        for action in ("drop", "repeat", "cases", "hash", "bits", "control", "timeout", "unstable"):
            rows = json.loads(saved)
            rec = rows["A"]["execution"]
            data = rec["mutation_testing"]
            repair = data["repair"]
            pair = repair["trials"][0]
            if action == "drop":
                del data["repair"]
            elif action == "repeat":
                pair[1] = pair[0]
            elif action == "cases":
                repair["cases"].pop()
            elif action == "hash":
                repair["sha256"] = "0"*64
            elif action == "bits":
                pair[0]["bits"] = "1"*len(repair["cases"])
            elif action == "control":
                repair["after"] = repair["before"]
            elif action == "timeout":
                pair[1]["result"] = "timeout"
            else:
                pair[1]["bits"] = pair[1]["bits"][::-1]
                pair[1]["output"] = mutation.digest(("M:" + pair[1]["bits"]).encode())
            data["binding"] = mutation.seal(rec, data)
            raw = json.dumps(rows).encode()
            pin[1].write_bytes(raw)
            audit = self.h.call("check", *pin[:-1], mutation.digest(raw), code=1)
            self.assertIn("A", audit["issues"])
            self.assertEqual(audit["mutation_testing"]["killed"], 0)
        pin[1].write_bytes(saved)
        self.rule["source"] = "changed"
        self.h.call("check", *pin, code=1)

    def test_existing_coverage_gap_remains_open(self):
        self.prepare("app.rate(10)")
        report = self.h.call("check", *self.capture(), "--require-execution-coverage", code=1)
        self.assertEqual(report["mutation_testing"]["killed"], 1)
        self.assertNotEqual(report["execution_coverage"]["status"], "covered")

    def test_generated_runtime_failure_gets_no_credit(self):
        # Only the mutant raises at the new, contract-sampled point.
        current = "def rate(n):\n    if n < 10:\n        return 0 // (10 - n) + 1\n    return 0\n"
        self.runner.prepare(current.replace("< 10", "< 8"), current, "app.rate(9)")
        audit = self.h.call("check", *self.capture(), code=1)
        self.assertEqual(audit["mutation_testing"]["inconclusive"], 1)
        self.assertFalse(self.out.exists())


@unittest.skipUnless(os.name == "nt" and shutil.which("dotnet.exe"), "Needs Windows and SDK")
class SdkRepair(unittest.TestCase):
    def test_sdk_return_value(self):
        h = original.windows.CompiledTests()
        h.setUp()
        self.addCleanup(h.doCleanups)
        sdk = shutil.which("dotnet.exe")
        spec = dict(source="contract", check="constant", expected="ok", targets=["main.cs", "rate.cs"],
                    run=["app.exe"], framework=h.framework(sdk), build=["dotnet.exe", "main.cs", "rate.cs"],
                    mutations=["rate.cs"], strengthen=dict(source="rate table", caller="main.cs",
                                                         function="Policy.Rate", ranges=[[2, 2, 42]]))
        main = 'class App {static void Main() {Policy.Rate(2); System.Console.Write("ok");}}'
        body = "class Policy {\n public static int Rate(int n) {\n return 42;\n }\n}"
        h.prepare({"main.cs": main, "rate.cs": body.replace("42", "1")}, {"rate.cs": body}, spec)
        path = h.root.parent / "regression.cs"
        pin = h.capture("--build", sdk, "main.cs", "rate.cs", "--mutate", "rate.cs", "--strengthen", path)
        item = h.call("check", *pin)["mutation_testing"]["mutants"][0]
        self.assertEqual(item["checks"]["R"]["witnesses"], [2])
        self.assertTrue(path.exists())
