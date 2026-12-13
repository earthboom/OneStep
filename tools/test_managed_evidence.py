"""Real managed assemblies, CLR observations, trusted audits and reruns."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parent
CSC = Path(os.environ.get("WINDIR", "C:/Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
LIB = """namespace Demo {
    public static class Maths {
        public static int Double(int n) {
            int result = n * 2;
            OneStepEvidence.Executed();
            return result;
        }
    }
}"""
HOST = """class Host {
    static void Main() {
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        System.Console.WriteLine(Demo.Maths.Double(21));
    }
}"""
CALL = "Demo.Maths.Double(21)"
LOAD = "OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);"


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Requires .NET Framework csc.exe")
class ManagedEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="managed check ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.host = self.root / "host.cs"
        self.host.write_text(HOST)
        self.source = self.root / "math.cs"
        self.source.write_text(LIB)
        self.dll = self.root / "math.dll"
        self.module = dict(sources=["math.cs"], functions=["Demo.Maths.Double(System.Int32)"])
        self.spec = dict(source="contract", check="integer overload", expected="42",
                         targets=["math.cs", "host.cs"], build=["csc.exe", "host.cs"],
                         run=["host.exe"], modules={"math.dll": self.module})
        self.specs = {"R": self.spec}

    def call(self, tool, *args, code=0):
        result = subprocess.run([sys.executable, "-B", TOOLS / (tool + "_evidence.py"),
                                 "spec.json", *args], cwd=self.root, capture_output=True, timeout=60)
        self.assertEqual(code, result.returncode, (result.stdout, result.stderr))
        return result.stderr if code == 2 else json.loads(result.stdout)

    def capture(self, code=0, prior=None):
        (self.root / "spec.json").write_text(json.dumps(self.specs))
        out = "again.json" if prior else "run.json"
        args = ["--build", getattr(self, "compiler", CSC), "host.cs"]
        for name, mod in self.spec["modules"].items():
            args.extend(["--module", name, *mod["sources"]])
        if prior:
            args = [*prior, "--reuse-build"]
        data = self.call("run", "R", "--out", out, *args, "--", "host.exe", code=code)
        if code == 2:
            return data
        pin = ("--results", out, "--trusted", data["sha256"])
        self.assertEqual(self.call("check", *pin, code=code)["complete"], code == 0)
        self.row = json.loads((self.root / out).read_bytes())["R"]
        self.record = self.row["execution"]
        return pin

    def test_call_and_fresh_trace(self):
        pin = self.capture()
        first = self.record
        self.capture(prior=pin)
        self.assertNotEqual(first["trace_id"], self.record["trace_id"])
        for record in (first, self.record):
            image = record["loaded"]["math.dll"]
            build = record["modules"]["math.dll"]
            self.assertEqual(image["path"], str(self.dll))
            self.assertEqual(image["sha256"], hashlib.sha256(self.dll.read_bytes()).hexdigest())
            self.assertEqual(image["pid"], record["image"]["pid"])
            self.assertEqual(image["functions"], self.module["functions"])
            self.assertEqual(image["mvid"], build["mvid"])
            self.assertEqual(image["assembly"], build["assembly"])
            self.assertTrue(image["assembly"].startswith("math, Version="))

    def test_load_only_blocks_consumer(self):
        self.specs["I"] = dict(self.spec, depends_on=["R"])
        self.host.write_text(HOST.replace(CALL, "42"))
        pin = self.capture(code=1)
        self.assertFalse(self.call("check", *pin, "--before", "I", code=1)["ready"])
        self.assertEqual(self.row["status"], "BLOCKED")
        self.assertEqual(self.row["observed"], "42")
        self.assertIn("execution unverified", self.row["reason"])

    def test_absent(self):
        self.host.write_text(HOST.replace(LOAD, "").replace(CALL, "42"))
        self.capture(code=1)
        self.assertIn("load unverified", self.row["reason"])

    def test_other_overload(self):
        self.source.write_text(LIB.replace("public static int", """
        public static int Double(long n) { OneStepEvidence.Executed(); return 42; }
        public static int"""))
        self.host.write_text(HOST.replace(CALL, "Demo.Maths.Double(21L)"))
        self.capture(code=1)
        self.assertEqual(self.record["loaded"]["math.dll"]["functions"], ["Demo.Maths.Double(System.Int64)"])
        self.assertIn("System.Int32", self.row["reason"])

    def reflection(self, setup, load):
        self.host.write_text(HOST.replace(LOAD, setup + """
        var asm = System.Reflection.Assembly.""" + load + ";").replace(
            CALL, 'asm.GetType("Demo.Maths").GetMethod("Double").Invoke(null, new object[]{21})'))

    def test_reflection_without_load_marker(self):
        self.reflection("", 'LoadFrom("math.dll")')
        self.capture()

    def test_identical_copy_at_other_path(self):
        self.reflection('System.IO.File.Copy("math.dll", "copy.dll");', 'LoadFrom("copy.dll")')
        self.assertIn(b"Unexpected module image", self.capture(code=2))
        self.assertEqual(self.dll.read_bytes(), (self.root / "copy.dll").read_bytes())

    def test_no_file_location(self):
        self.reflection("", 'Load(System.IO.File.ReadAllBytes("math.dll"))')
        self.assertIn(b"missing assembly location", self.capture(code=2))

    def test_host_marker_cannot_claim_call(self):
        self.host.write_text(HOST.replace(LOAD, "OneStepEvidence.Executed();").replace(CALL, "42"))
        self.assertIn(b"Unexpected module image", self.capture(code=2))

    def test_stale_source_and_changed_file(self):
        pin = self.capture()
        self.source.write_text(LIB + "\n// edit")
        self.call("check", *pin, code=1)
        self.capture(code=2, prior=pin)
        self.source.write_text(LIB)
        self.dll.write_bytes(self.dll.read_bytes() + b"changed")
        self.call("check", *pin, code=1)
        self.capture(code=2, prior=pin)

    def test_audit_rejects_mixed_observations_even_with_new_digest(self):
        self.capture()
        for key in ("assembly", "mvid", "trace_id", "pid", "method", "sha256", "path"):
            with self.subTest(key=key):
                row = copy.deepcopy(self.row)
                row["execution"]["loaded"]["math.dll"][key] = "changed"
                raw = json.dumps({"R": row}).encode()
                (self.root / "mixed.json").write_bytes(raw)
                self.call("check", "--results", "mixed.json", "--trusted",
                          hashlib.sha256(raw).hexdigest(), code=1)

    def test_second_dll_cannot_borrow_a_call(self):
        self.spec["modules"]["extra.dll"] = self.module
        self.reflection("", 'LoadFrom("math.dll")')
        self.capture(code=1)
        self.assertIn("extra.dll", self.row["reason"])
        self.assertIn("math.dll", self.record["loaded"])

    def test_both_assemblies_must_report_their_own_method(self):
        self.spec["modules"]["extra.dll"] = self.module
        self.reflection("", 'LoadFrom("math.dll")')
        self.host.write_text(self.host.read_text().replace("System.Console.WriteLine", """
        System.Reflection.Assembly.LoadFrom("extra.dll").GetType("Demo.Maths")
            .GetMethod("Double").Invoke(null, new object[]{21});
        System.Console.WriteLine"""))
        self.capture()
        loaded = self.record["loaded"]
        self.assertNotEqual(loaded["math.dll"]["mvid"], loaded["extra.dll"]["mvid"])
        for image in loaded.values():
            self.assertEqual(image["functions"], self.module["functions"])

    def test_live_identity_mismatch_with_unchanged_file_hash(self):
        import binary_evidence
        self.capture()
        for field in ("mvid", "assembly"):
            with self.subTest(field=field):
                modules = copy.deepcopy(self.record["modules"])
                modules["math.dll"][field] = "wrong"
                with self.assertRaisesRegex(ValueError, "Loaded assembly differs"):
                    binary_evidence.launch(self.root / "host.exe", self.record["build"]["sha256"],
                                           [], self.root, 15, modules)

    def use_sdk(self):
        self.compiler = shutil.which("dotnet.exe")
        if not self.compiler:
            self.skipTest("Requires Windows .NET SDK")
        version = subprocess.run([self.compiler, "--version"], cwd=self.root, capture_output=True)
        if version.returncode or int(version.stdout.split(b".")[0]) < 8:
            self.skipTest("Requires .NET SDK 8+")
        major = int(version.stdout.split(b".")[0])
        self.spec.update(build=["dotnet.exe", "host.cs"], framework=f"net{major}.0")

    def test_sdk_host_and_sidecars(self):
        self.use_sdk()
        pin = self.capture()
        self.capture(prior=pin)
        files = self.record["build"]["runtime_files"]
        self.assertEqual(set(files), {"host.dll", "host.deps.json", "host.runtimeconfig.json"})
        host = self.record["loaded"]["host.dll"]
        self.assertEqual(host["mvid"], files["host.dll"]["mvid"])
        self.assertEqual(host["pid"], self.record["loaded"]["math.dll"]["pid"])
        for name in files:
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                self.call("check", *pin, code=1)
                path.write_bytes(original)

    def test_sdk_load_only(self):
        self.use_sdk()
        self.host.write_text(HOST.replace(CALL, "42"))
        self.capture(code=1)
        self.assertIn("execution unverified", self.row["reason"])

    def test_malformed_declarations(self):
        self.module["functions"] = ["Double"]
        self.assertIn(b"qualified method", self.capture(code=2))
        self.module["functions"] = ["Demo.Maths.Double(System.Int32)"]
        self.module["sources"] = ["lib.cpp"]
        self.assertIn(b"declared sources", self.capture(code=2))
        self.assertFalse(self.dll.exists())


if __name__ == "__main__":
    unittest.main()
