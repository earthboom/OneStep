"""Real Windows sender attribution and persisted receiver outputs."""
import json
import os
import shutil
import subprocess
import unittest

import test_task_evidence as fixture
from test_effect_evidence import QUEUE


def program(case, native=False):
    source = fixture.NATIVE if native else fixture.BATCH
    if case == "silent":
        source = "\n".join(line for line in source.splitlines()
                           if '"second"' not in line or ("ONESTEP_" not in line and "OneStepEvidence." not in line))
    if native:
        first = 'ONESTEP_COMMIT_TASK(L"first", type, argv[1], a);'
        second = 'ONESTEP_COMMIT_TASK(L"second", next, input, b);'
        marker = 'puts("OK");'
    else:
        first = 'OneStepEvidence.CommitTask("first", type, args[0], a.ToString());'
        second = 'OneStepEvidence.CommitTask("second", next, input, b.ToString());'
        marker = 'System.Console.WriteLine("OK");'
    if case == "wrong":
        second = second.replace(", b", ", a")
    if case == "missing":
        second = ""
    if case == "duplicate":
        second += "\n        " + second
    return source.replace(marker, first + "\n        " + second + "\n        " + marker)


@unittest.skipUnless(os.name == "nt" and fixture.CSC.is_file(), "Requires Windows Framework compiler")
class Sender(unittest.TestCase):
    def setUp(self):
        self.app = app = fixture.TaskEvidence()
        app.setUp()
        self.addCleanup(app.doCleanups)
        self.queue = app.root / "queue.json"
        self.queue.write_text(json.dumps(QUEUE))
        app.spec["tasks"]["receiver"] = "queue.json"
        app.spec["targets"].append("queue.json")
        app.source.write_text(program("silent"))

    def run_case(self, code=0, prior=None):
        return self.app.capture(code=code, prior=prior, receiver="queue.json")

    def test_sender_and_reuse(self):
        app = self.app
        pin = self.run_case()
        one, two = app.rows
        self.assertEqual(two["origin"], "observer-only")
        self.assertEqual(one["writer"], two["writer"])
        writer = two["writer"]
        self.assertEqual(writer["method"], "GetNamedPipeClientProcessId")
        self.assertEqual(writer["client_pid"], app.record["image"]["pid"])
        self.assertNotEqual(writer["client_pid"], writer["receiver_pid"])
        path = app.root / writer["path"]
        self.assertEqual([json.loads(line)["result"] for line in path.read_text().splitlines()], ["63", "88"])
        self.assertIn(b"--receiver", app.capture(prior=pin, code=2))
        self.run_case(prior=pin)
        self.assertNotEqual(app.rows[0]["writer"]["path"], writer["path"])
        path.write_text("changed")
        audit = app.call("check", *pin, "--show-work", code=1)
        self.assertFalse(audit["complete"])
        self.assertFalse(audit["work"])

    @unittest.skipUnless(fixture.CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
    def test_native(self):
        app = self.app
        (app.root / "batch.cpp").write_text(program("silent", True))
        app.spec.update(build=["cl.exe", "batch.cpp"], targets=["batch.cpp", *app.spec["targets"][1:]])
        app.build = ["--build", fixture.CL, "batch.cpp"]
        self.run_case()
        self.assertEqual(app.rows[1]["writer"]["client_pid"], app.record["image"]["pid"])

    def test_child_accepted_by_identity(self):
        self.family(True)
        self.run_case()
        for task in self.app.rows:
            self.assertIn(str(task["writer"]["client_pid"]), self.app.record["children"])

    def test_host_attempts_on_behalf_of_child(self):
        self.family(False)
        self.run_case(1)
        proof = self.app.record["observation"]
        self.assertEqual([r["pid"] for r in proof["receiver"]["rejected"]],
                         [self.app.record["image"]["pid"]] * 2)
        self.assertEqual(proof["after"]["commits"], [])
        self.assertIn("misattributed", self.app.row["reason"])

    def family(self, child_sends):
        app = self.app
        self.queue.write_text(json.dumps({k: dict(v, exe="worker.exe") for k, v in QUEUE.items()}))
        send = """
        if (!OneStepEvidence.CommitTask("first","scale/3","21","63")) {}
        if (!OneStepEvidence.CommitTask("second","scale/4","22","88")) {}
"""
        app.source.write_text("""class Batch {
    static void Main() {
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe");
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
        SEND
        System.Console.WriteLine("OK");
    }
}""".replace("SEND", "" if child_sends else send))
        (app.root / "worker.cs").write_text("""class Worker {
    static void Main() {
        OneStepEvidence.Executed();
        SEND
    }
}""".replace("SEND", send if child_sends else ""))
        app.spec["targets"].append("worker.cs")
        app.spec["children"] = {"worker.exe": dict(sources=["worker.cs"], entry="Worker.Main()")}
        app.build.extend(["--child", "worker.exe", "worker.cs"])

    def test_same_executable_different_instance(self):
        self.family(True)
        app = self.app
        app.spec["children"]["worker.exe"].update(count=2, entry="Worker.Main(System.String[])")
        app.source.write_text(app.source.read_text().replace(
            "System.Diagnostics.Process.Start(start);", """
            start.Arguments = "report";
            System.Diagnostics.Process.Start(start).WaitForExit();
            start.Arguments = "deliver";
            System.Diagnostics.Process.Start(start);"""))
        worker = app.root / "worker.cs"
        worker.write_text(worker.read_text().replace("Main()", "Main(string[] args)").replace(
            "OneStepEvidence.Executed();", """OneStepEvidence.Executed();
        if (args[0] == "report") {
            OneStepEvidence.QueueTask("worker.exe","first","scale/3","21");
            OneStepEvidence.BeginTask("first","scale/3","21");
            OneStepEvidence.FinishTask("first","63");
            return;
        }"""))
        self.run_case(1)
        self.assertEqual(app.row["status"], "FAIL")
        self.assertIn("differs from external commit", app.row["reason"])
        self.assertNotEqual(app.record["task_events"][0]["pid"],
                            app.record["observation"]["after"]["commits"][0]["pid"])

    def test_duplicate_even_with_both_outputs(self):
        self.app.source.write_text(program("duplicate"))
        self.run_case(1)
        self.assertEqual(len(self.app.record["observation"]["after"]["commits"]), 2)
        self.assertIn("duplicate", self.app.row["reason"])

    def test_require_explicit_queue(self):
        self.assertIn(b"--receiver", self.app.capture(code=2))
        self.assertIn(b"--receiver", self.app.capture(code=2, receiver="wrong.json"))
        self.app.spec["tasks"]["observer"] = "other.py"
        self.assertIn(b"separate observer", self.app.capture(code=2))

    def test_concurrent_and_unicode(self):
        app = self.app
        self.queue.write_text(json.dumps({"é" + str(i): dict(QUEUE["first"], effects={
            "out:é" + str(i): {"result": True}}) for i in range(12)}))
        app.spec["tasks"] = dict(receiver="queue.json", oracle="reference.py", min=12)
        app.source.write_text(r"""class Batch {
    static void Main() {
        var threads = new System.Threading.Thread[12];
        for (int i = 0; i < threads.Length; i++) {
            threads[i] = new System.Threading.Thread(k => {
                if (!OneStepEvidence.CommitTask("\u00e9" + k, "scale/3", "21", "63"))
                    throw new System.Exception();
            });
            threads[i].Start(i);
        }
        foreach (var t in threads) t.Join();
        System.Console.WriteLine("OK");
    }
}""")
        self.run_case()
        self.assertEqual(len(app.rows), 12)

    def test_unrelated_process_cannot_publish(self):
        import sys
        import time
        app = self.app
        app.source.write_text("""class Batch {
    static void Main() {
        System.IO.File.WriteAllText("endpoint", System.Environment.GetEnvironmentVariable("ONESTEP_RECEIVER"));
        System.Threading.Thread.Sleep(15000);
    }
}""")
        (app.root / "spec.json").write_text(json.dumps(app.specs))
        command = [sys.executable, "-B", fixture.TOOLS / "run_evidence.py", "spec.json",
                   "batch", "--out", "first.json", "--timeout", "8", *app.build,
                   "--receiver", "queue.json", "--oracle", "reference.py", "--", *app.spec["run"]]
        with subprocess.Popen(command, cwd=app.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as run:
            deadline = time.monotonic() + 12
            endpoint = app.root / "endpoint"
            while run.poll() is None and time.monotonic() < deadline:
                try:
                    name = endpoint.read_text()
                    if name:
                        break
                except OSError:
                    pass
                time.sleep(0.02)
            else:
                self.fail("No live receiver")
            with open("\\\\.\\pipe\\" + name, "r+b", buffering=0) as client:
                client.write("first\0scale/3\0".encode("utf-16-le") + "21\0".encode("utf-16-le")
                             + "63".encode("utf-16-le"))
                _, error = run.communicate(timeout=12)
            self.assertEqual(run.returncode, 2)
            self.assertIn(b"not a verified process", error)
        self.assertEqual([p.read_bytes() for p in app.root.glob("received-*.jsonl")], [b""])

    def test_missing_receiver_output(self):
        pin = self.run_case()
        app = self.app
        path = app.root / app.rows[0]["writer"]["path"]
        path.rename(app.root / "moved.jsonl")
        self.assertFalse(app.call("check", *pin, code=1)["complete"])

    def test_sdk(self):
        compiler = shutil.which("dotnet.exe")
        if not compiler:
            self.skipTest("Requires .NET SDK")
        app = self.app
        version = subprocess.run([compiler, "--version"], cwd=app.root, capture_output=True)
        if version.returncode or int(version.stdout.split(b".")[0]) < 8:
            self.skipTest("Requires .NET SDK 8+")
        app.spec.update(framework="net%d.0" % int(version.stdout.split(b".")[0]),
                        build=["dotnet.exe", "batch.cs"])
        app.build = ["--build", compiler, "batch.cs"]
        self.run_case()
        self.assertEqual(app.rows[0]["writer"]["client_pid"], app.record["image"]["pid"])


if __name__ == "__main__":
    unittest.main()
