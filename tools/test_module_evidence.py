"""Exercise native DLL evidence with a real host in an MSVC developer shell."""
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
CL = shutil.which("cl.exe")
HOST = """#include <onestep_module.h>
int main(int argc, char **argv) {
    HMODULE m = LoadLibraryA(argv[1]);
    if (!m) return 1;
    ONESTEP_LOADED(m);
    auto compute = (int (*)(int))GetProcAddress(m, "Compute");
    if (!compute) return 2;
    int answer = compute(21);
    FreeLibrary(m);
    printf("%d", answer);
}"""
PLUGIN = """#include <onestep_module.h>
extern "C" __declspec(dllexport) int Compute(int n) {
    int result = n * 2;
    ONESTEP_EXECUTED();
    return result;
}"""


@unittest.skipUnless(os.name == "nt" and CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
class ModuleEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="module check ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.dll = self.root / "plugins" / "double.dll"
        self.dll.parent.mkdir()
        self.source = self.root / "double.cpp"
        self.source.write_text(PLUGIN)
        self.host = self.root / "host.cpp"
        self.host.write_text(HOST)
        self.name = "plugins/double.dll"
        self.module = dict(sources=["double.cpp"], functions=["Compute"])
        self.spec = dict(source="contract", check="double 21", expected="42",
                         targets=["double.cpp", "host.cpp"], build=["cl.exe", "host.cpp"],
                         run=["host.exe", self.name], modules={self.name: self.module})
        self.specs = {"R": self.spec}

    def call(self, tool, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", TOOLS / (tool + "_evidence.py"),
                               "spec.json", *args], cwd=self.root, capture_output=True, timeout=45)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return proc.stderr if code == 2 else json.loads(proc.stdout)

    def run_host(self, out="run.json", prior=None, code=0):
        (self.root / "spec.json").write_text(json.dumps(self.specs))
        if prior:
            options = [*prior, "--reuse-build"]
        else:
            options = ["--build", CL, "host.cpp"]
            for name, mod in self.spec["modules"].items():
                options.extend(["--module", name, *mod["sources"]])
        data = self.call("run", "R", "--out", out, "--timeout", "10", *options,
                         "--", *self.spec["run"], code=code)
        if code == 2:
            return data
        pin = ("--results", out, "--trusted", data["sha256"])
        self.assertEqual(self.call("check", *pin, code=code)["complete"], code == 0)
        return pin

    def row(self, name="run.json"):
        return json.loads((self.root / name).read_bytes())["R"]

    def test_real_call_then_unload_and_repeat(self):
        pin = self.run_host()
        old = self.row()["execution"]
        self.run_host("again.json", pin)
        new = self.row("again.json")["execution"]
        self.assertNotEqual(old["trace_id"], new["trace_id"])
        for record in (old, new):
            image = record["loaded"][self.name]
            self.assertEqual(image["pid"], record["image"]["pid"])
            self.assertEqual(image["path"], str(self.dll))
            self.assertEqual(image["functions"], ["Compute"])
            self.assertEqual(image["sha256"], hashlib.sha256(self.dll.read_bytes()).hexdigest())

    def test_loaded_only_with_correct_stdout_is_blocked(self):
        self.host.write_text(HOST.replace("compute(21)", "42"))
        self.run_host(code=1)
        row = self.row()
        self.assertEqual(row["status"], "BLOCKED")
        self.assertEqual(row["observed"], "42")
        self.assertEqual(row["execution"]["loaded"][self.name]["functions"], [])
        self.assertIn("execution unverified", row["reason"])

    def test_faked_output_without_load_is_blocked(self):
        self.host.write_text('#include <stdio.h>\nint main(){puts("42");}')
        self.run_host(code=1)
        self.assertIn("load unverified", self.row()["reason"])

    def test_all_requested_functions_are_required(self):
        self.module["functions"].append("Refund")
        self.run_host(code=1)
        self.assertIn("Refund", self.row()["reason"])

    def test_wrong_path_with_identical_bytes_rejected(self):
        self.host.write_text(HOST.replace("HMODULE m = LoadLibraryA(argv[1]);",
                             'CopyFileA(argv[1], "other.dll", TRUE); HMODULE m = LoadLibraryA("other.dll");'))
        self.assertIn(b"Unexpected module image", self.run_host(code=2))
        self.assertEqual((self.root / "other.dll").read_bytes(), self.dll.read_bytes())

    def test_changed_dll_source_and_replacement_block_rerun(self):
        pin = self.run_host()
        self.source.write_text(PLUGIN + "\n// new revision")
        self.call("check", *pin, code=1)
        self.run_host("stale.json", pin, code=2)
        self.source.write_text(PLUGIN)
        self.call("check", *pin)
        self.dll.write_bytes(self.dll.read_bytes() + b"different")
        self.call("check", *pin, code=1)
        self.run_host("swap.json", pin, code=2)
        self.run_host("build.json", code=2)

    def test_second_plugin_cannot_borrow_the_first_call(self):
        self.spec["modules"]["extra.dll"] = self.module
        self.run_host(code=1)
        self.assertIn("extra.dll", self.row()["reason"])
        self.assertIn(self.name, self.row()["execution"]["loaded"])

    def test_two_loaded_plugins_are_verified_separately(self):
        self.spec["modules"]["extra.dll"] = self.module
        self.host.write_text(HOST.replace("    printf", """
    HMODULE other = LoadLibraryA("extra.dll");
    if (!other) return 3;
    auto second = (int (*)(int))GetProcAddress(other, "Compute");
    if (!second || second(21) != answer) return 4;
    FreeLibrary(other);
    printf"""))
        self.run_host()
        record = self.row()["execution"]
        self.assertEqual(set(record["loaded"]), {self.name, "extra.dll"})
        for image in record["loaded"].values():
            self.assertEqual(image["functions"], ["Compute"])
            self.assertEqual(image["trace_id"], record["trace_id"])

    def test_missing_module_receipt_blocks_consumer(self):
        self.specs["I"] = dict(self.spec, depends_on=["R"])
        self.host.write_text(HOST.replace("compute(21)", "42"))
        pin = self.run_host(code=1)
        gate = self.call("check", *pin, "--before", "I", code=1)
        self.assertFalse(gate["ready"])

    def test_markers_in_host_cannot_satisfy_dll_requirement(self):
        self.host.write_text(HOST.replace("ONESTEP_LOADED(m);", "ONESTEP_EXECUTED();"))
        self.assertIn(b"Unexpected module image", self.run_host(code=2))

    def test_missing_explicit_build_and_invalid_paths(self):
        (self.root / "spec.json").write_text(json.dumps({"R": self.spec}))
        self.call("run", "R", "--out", "run.json", "--build", CL, "host.cpp",
                  "--", *self.spec["run"], code=2)
        for name in ("../x.dll", "a.exe", "other:stream.dll"):
            self.spec["modules"] = {name: self.module}
            self.run_host(code=2)
        self.assertFalse(self.dll.exists())
