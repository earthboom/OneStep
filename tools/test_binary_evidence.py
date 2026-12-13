"""Windows integration tests build a real short-lived executable, including failure cases."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


TOOLS = Path(__file__).resolve().parent
CSC = Path(os.environ.get("WINDIR", "")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
SOURCE = """using System;
using System.IO;
class App {
    static int Main(string[] args) {
        File.WriteAllText("started.txt", "current");
        Console.WriteLine("v" + args[0]);
        return 0;
    }
}
"""


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Requires Windows .NET Framework compiler")
class CompiledEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="check exe ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "main.cs"
        self.source.write_text(SOURCE)
        self.spec = dict(source="contract", check="display", expected="v2", targets=["main.cs"],
                         build=["csc.exe", "main.cs"], run=["candidate.exe", "2"])
        self.specs = {"R": self.spec}
        self.exe = self.root / "candidate.exe"
        self.marker = self.root / "started.txt"
        self.save()

    def save(self):
        (self.root / "spec.json").write_text(json.dumps(self.specs))

    def call(self, name, *args, code=0):
        proc = subprocess.run([sys.executable, "-B", str(TOOLS / (name + "_evidence.py")),
                               "spec.json", *args], cwd=self.root, capture_output=True, timeout=30)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout) if code != 2 else proc.stderr

    def build(self, out="run.json", code=0, *opts):
        args = opts or ("--build", CSC, self.source.name)
        result = self.call("run", "R", "--out", out, *args, "--", *self.spec["run"], code=code)
        if code == 2:
            return result
        return ("--results", out, "--trusted", result["sha256"])

    def record(self, out="run.json"):
        return json.loads((self.root / out).read_bytes())["R"]["execution"]

    def test_end_to_end_and_fresh_process_on_rerun(self):
        pin = self.build()
        self.assertTrue(self.call("check", *pin)["complete"])
        rec = self.record()
        self.assertEqual(rec["stdout"].strip(), "v2")
        self.assertEqual(rec["image"]["path"], str(self.exe))
        self.assertEqual(rec["build"]["sha256"], hashlib.sha256(self.exe.read_bytes()).hexdigest())
        self.assertEqual(rec["image"]["sha256"], rec["build"]["sha256"])
        self.assertGreater(rec["image"]["pid"], 0)
        self.marker.write_text("waiting")
        again = self.build("again.json", 0, *pin, "--reuse-build")
        self.assertTrue(self.call("check", *again)["complete"])
        self.assertEqual(self.marker.read_text(), "current")
        self.assertEqual(self.record("again.json")["reused_from"], rec["id"])
        self.assertNotEqual(again[-1], pin[-1])

    def test_changed_source_blocks_audit_rerun_and_old_binary(self):
        pin = self.build()
        old = self.exe.read_bytes()
        self.marker.write_text("waiting")
        self.source.write_text(SOURCE.replace('"v"', '"new"'))
        self.call("check", *pin, code=1)
        self.build("again.json", 2, *pin, "--reuse-build")
        self.assertIn(b"differs", self.build("fresh.json", 2))
        self.assertEqual(self.exe.read_bytes(), old)
        self.assertEqual(self.marker.read_text(), "waiting")

    def test_changed_binary_blocks_consumer(self):
        self.specs["I"] = dict(self.spec, depends_on=["R"])
        self.save()
        pin = self.build()
        self.call("check", *pin, "--before", "I")
        self.exe.write_bytes(self.exe.read_bytes() + b"different")
        self.marker.write_text("waiting")
        self.call("check", *pin, "--before", "I", code=1)
        self.build("second.json", 2, *pin, "--reuse-build")
        self.assertEqual(self.marker.read_text(), "waiting")

    def test_bad_build_cannot_fall_back_to_existing_exe(self):
        self.build()
        self.marker.write_text("waiting")
        self.source.write_text("broken")
        self.assertIn(b"Build failed", self.build("broken.json", 2))
        self.assertEqual(self.marker.read_text(), "waiting")

    def test_reject_wrong_image_before_entry_point_even_with_identical_bytes(self):
        import binary_evidence
        self.build()
        other = self.root / "other.exe"
        shutil.copyfile(self.exe, other)
        self.marker.write_text("waiting")
        with mock.patch.object(binary_evidence, "process_image", return_value=other):
            with self.assertRaisesRegex(ValueError, "OS process image"):
                binary_evidence.launch(self.exe, self.record()["build"]["sha256"], ["2"], self.root, 10)
        self.assertEqual(self.marker.read_text(), "waiting")

    def test_explicit_build_and_safe_output_required(self):
        self.call("run", "R", "--out", "run.json", "--", *self.spec["run"], code=2)
        self.build("bad.json", 2, "--build", CSC, "other.cs")
        self.build("bad.json", 2, "--build", "csc.exe", "main.cs")
        for name in ["../escape.exe", "other.cmd", str(self.exe), "file:stream.exe"]:
            self.spec["run"][0] = name
            self.save()
            self.build("bad.json", 2)
        self.assertFalse(self.exe.exists())

    def test_correct_text_with_nonzero_exit_is_not_a_pass(self):
        self.source.write_text(SOURCE.replace("return 0", "return 9"))
        pin = self.build("run.json", 1)
        self.assertEqual(self.record()["exit"], 9)
        self.call("check", *pin, code=1)
