"""Real compiled coverage through planning, trusted capture, audit and reuse."""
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

import compiled_coverage as coverage
from test_child_evidence import PARENT, WORKER, SPEC
from test_module_evidence import CL, HOST as NATIVE, PLUGIN
from test_managed_evidence import CSC, HOST, LIB

TOOLS = Path(__file__).resolve().parent


class RangeTests(unittest.TestCase):
    def setUp(self):
        self.files = {"app.cs": dict(sha256="abcd", points={"app.exe": dict(lines=[3, 4])})}
        self.meta = {"app.exe": dict(identifier="123", sources={"app.cs": "stage/app.cs"})}
        self.xml = """<results><modules><module id="123" name="app.exe">
        <source_files><source_file id="1" path="stage/app.cs" checksum_type="SHA256" checksum="abcd"/></source_files>
        <functions><function><ranges>
        <range source_id="1" start_line="3" end_line="4" covered="yes"/>
        <range source_id="1" start_line="4" end_line="4" covered="partial"/>
        </ranges></function></functions></module></modules></results>"""

    def test_partial_line_not_credited(self):
        hits, mapped = coverage.observations(self.xml, self.files, self.meta)
        self.assertEqual(hits["app.cs"], [["app.exe", "line:3"]])
        self.assertEqual(len(mapped["app.cs"]), 2)

    def test_wrong_identity_path_or_checksum(self):
        for key in ("123", "abcd", "app.exe"):
            with self.assertRaises(ValueError):
                coverage.observations(self.xml.replace(key, "different"), self.files, self.meta)
        hits, mapped = coverage.observations(self.xml.replace("stage/", "other/"), self.files, self.meta)
        self.assertFalse(hits["app.cs"] or mapped["app.cs"])


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Needs Windows and .NET Framework")
class CompiledTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="line coverage ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "repo"
        self.root.mkdir()

    def prepare(self, files, changes, spec):
        self.spec = spec
        self.write(".gitignore", "*.exe\n*.pdb\n*.dll\n*.deps.json\n*.runtimeconfig.json\n")
        for name, body in files.items():
            self.write(name, body)
        for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "base"]):
            subprocess.run(["git", "-c", "core.hooksPath=.none", "-c", "commit.gpgsign=false",
                            "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
                           cwd=self.root, check=True, timeout=15, capture_output=True)
        for name, body in changes.items():
            self.write(name, body)
        self.write("spec.json", json.dumps({"R": spec}))

    def write(self, name, body):
        (self.root / name).write_text(body, encoding="utf8")

    def call(self, tool, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", TOOLS / (tool + "_evidence.py"), "spec.json", *args],
                              cwd=self.root, capture_output=True, timeout=100)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout) if code != 2 else proc.stderr

    def capture(self, *args, name="result"):
        path = self.root.parent / (name + ".json")
        result = self.call("run", "R", "--out", path, *args, "--", *self.spec["run"])
        self.assertEqual(result["status"], "PASS")
        self.record = json.loads(path.read_bytes())["R"]["execution"]
        return ("--results", path, "--trusted", result["sha256"])

    def module(self, compiler, miss=False):
        cpp = compiler == CL
        main, src = ("host.cpp", "math.cpp") if cpp else ("host.cs", "math.cs")
        body = PLUGIN if cpp else LIB
        fn = "Compute" if cpp else "Demo.Maths.Double(System.Int32)"
        run = ["host.exe", "math.dll"] if cpp else ["host.exe"]
        spec = dict(source="contract", check="double", expected="42", targets=[main, src],
                    build=[Path(compiler).name.lower(), main], run=run,
                    modules={"math.dll": dict(sources=[src], functions=[fn])})
        if spec["build"][0] == "dotnet.exe":
            spec["framework"] = self.framework(compiler)
        if miss:
            body = body.replace("return result;", "if (n < 0)\n                return 1;\n            return result;")
            previous = body.replace("return 1;", "return 2;")
        else:
            previous = body.replace("* 2", "* 3")
        self.prepare({main: NATIVE if cpp else HOST, src: previous}, {src: body}, spec)
        plan = self.call("check", "--plan", "--require-execution-coverage")
        self.assertEqual(plan["execution_coverage"]["files"][0]["required"], 1)
        pin = self.capture("--build", compiler, main, "--module", "math.dll", src)
        audit = self.call("check", *pin, "--require-execution-coverage", code=int(miss))
        file = audit["execution_coverage"]["files"][0]
        self.assertEqual(file["unmapped"], [])
        self.assertEqual(audit["complete"], not miss)
        if miss:
            self.assertEqual(file["missing"][0][0], "math.dll")
        else:
            self.assertEqual(file["observed"][0]["scope"], "math.dll")
        return pin

    def test_managed_library_reuse_and_tampering(self):
        pin = self.module(CSC)
        old = self.record["trace"]
        again = self.capture(*pin, "--reuse-build", name="second")
        self.assertTrue(self.call("check", *again)["complete"])
        self.assertNotEqual(old["binding"], self.record["trace"]["binding"])
        for field in ("trace", "image", "build"):
            data = json.loads(again[1].read_bytes())
            record = data["R"]["execution"]
            if field == "trace":
                record[field] = old
            elif field == "image":
                record[field]["pid"] += 1
            else:
                record["modules"]["math.dll"]["symbols"]["identifier"] = "0"*40
            path = self.root.parent / "bad.json"
            path.write_text(json.dumps(data))
            bad = self.call("check", "--results", path, "--trusted", hashlib.sha256(path.read_bytes()).hexdigest(), code=1)
            self.assertFalse(bad["complete"])
        self.write("math.pdb", "stale")
        self.assertIn("Stale debug symbols", self.call("check", *again, code=1)["issues"]["R"])
        self.call("run", "R", "--out", self.root.parent / "third.json", *again, "--reuse-build",
                  "--", *self.spec["run"], code=2)

    def test_called_managed_method_misses_changed_branch(self):
        self.module(CSC, True)

    @unittest.skipUnless(CL and os.environ.get("INCLUDE"), "Needs MSVC developer shell")
    def test_native_plugin(self):
        self.module(CL)

    @unittest.skipUnless(CL and os.environ.get("INCLUDE"), "Needs MSVC developer shell")
    def test_called_native_method_misses_changed_branch(self):
        self.module(CL, True)

    def framework(self, tool):
        if not tool:
            self.skipTest("Needs .NET SDK")
        major = int(subprocess.check_output([tool, "--version"], cwd=self.root).split(b".")[0])
        if major < 8:
            self.skipTest("Needs .NET 8+")
        return f"net{major}.0"

    def test_sdk_library(self):
        dotnet = shutil.which("dotnet.exe")
        self.framework(dotnet)
        self.module(dotnet)

    def test_sdk_entry_dll(self):
        dotnet = shutil.which("dotnet.exe")
        spec = dict(source="price", check="output", expected="42", targets=["app.cs"],
                    framework=self.framework(dotnet), build=["dotnet.exe", "app.cs"], run=["host.exe"])
        body = 'class App { static void Main() {\n System.Console.WriteLine(42);\n} }'
        self.prepare({"app.cs": body.replace("42", "41")}, {"app.cs": body}, spec)
        pin = self.capture("--build", dotnet, "app.cs")
        audit = self.call("check", *pin, "--require-execution-coverage")
        self.assertEqual(audit["execution_coverage"]["files"][0]["observed"][0]["scope"], "host.dll")

    def worker(self, source, partial=False):
        self.prepare({"parent.cs": PARENT, "worker.cs": source.replace("21", "19"),
                      "math.cs": LIB.replace("* 2", "* 3")},
                     {"math.cs": LIB, "worker.cs": source}, copy.deepcopy(SPEC["family"]))
        pin = self.capture("--build", CSC, "parent.cs", "--child", "worker.exe", "worker.cs",
                           "--module", "math.dll", "math.cs")
        audit = self.call("check", *pin, "--require-execution-coverage", code=int(partial))
        files = audit["execution_coverage"]["files"]
        if partial:
            worker = next(f for f in files if f["file"] == "worker.cs")
            self.assertEqual(worker["missing"], [["worker.exe", "line:5"]])
            self.assertEqual(worker["unmapped"], [])
            return
        self.assertEqual({f["observed"][0]["scope"] for f in files}, {"worker.exe", "math.dll"})

    def test_partly_executed_conditional_in_worker(self):
        self.worker(WORKER, True)

    def test_child_and_dll(self):
        self.worker(WORKER.replace("return Demo.Maths.Double(21)", "int n = Demo.Maths.Double(21);\n        return n"))
