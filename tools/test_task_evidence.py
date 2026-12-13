"""End-to-end runtime tasks with independent expectations and read-only audit."""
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

from test_managed_evidence import CSC, LIB
from test_module_evidence import CL

TOOLS = Path(__file__).resolve().parent
BATCH = """class Batch {
    static void Main(string[] args) {
        int n = int.Parse(args[0]);
        int factor = n % 5 + 2;
        string type = "scale/" + factor;
        OneStepEvidence.QueueTask("batch.exe", "first", type, args[0]);
        OneStepEvidence.BeginTask("first", type, args[0]);
        int a = n * factor;

        string next = "scale/" + (factor + 1);
        string input = (n + 1).ToString();
        OneStepEvidence.QueueTask("batch.exe", "second", next, input);
        OneStepEvidence.BeginTask("second", next, input);
        int b = (n + 1) * (factor + 1);
        OneStepEvidence.FinishTask("second", b.ToString());
        OneStepEvidence.FinishTask("first", a.ToString());
        System.Console.WriteLine("OK");
    }
}"""
NATIVE = """#include <onestep_module.h>
int wmain(int argc, wchar_t **argv) {
    int n = _wtoi(argv[1]);
    int factor = n % 5 + 2;
    wchar_t type[64], next[64], input[32], a[32], b[32];
    swprintf_s(type, L"scale/%d", factor);
    ONESTEP_QUEUE_TASK(L"batch.exe", L"first", type, argv[1]);
    ONESTEP_BEGIN_TASK(L"first", type, argv[1]);
    swprintf_s(a, L"%d", n * factor);
    swprintf_s(next, L"scale/%d", factor + 1);
    swprintf_s(input, L"%d", n + 1);
    ONESTEP_QUEUE_TASK(L"batch.exe", L"second", next, input);
    ONESTEP_BEGIN_TASK(L"second", next, input);
    swprintf_s(b, L"%d", (n + 1) * (factor + 1));
    ONESTEP_FINISH_TASK(L"second", b);
    ONESTEP_FINISH_TASK(L"first", a);
    puts("OK");
}"""
ORACLE = """import json, re, sys

def expected(task):
    match = re.fullmatch(r"scale/([1-9][0-9]?)", task["type"])
    if not match or not re.fullmatch(r"[1-9][0-9]*", task["input"]):
        return None
    return str(sum([int(task["input"])] * int(match[1])))

requests = json.load(sys.stdin)
print(json.dumps({key: expected(task) for key, task in requests.items()}))"""


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Requires Windows Framework compiler")
class TaskEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="runtime tasks ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "batch.cs"
        self.source.write_text(BATCH)
        self.reference = self.root / "reference.py"
        self.reference.write_text(ORACLE)
        self.spec = dict(source="scale", check="all generated tasks", expected="OK",
                         targets=["batch.cs", "reference.py"], build=["csc.exe", "batch.cs"],
                         run=["batch.exe", "21"], tasks=dict(oracle="reference.py", min=2,
                                                           required=["first", "second"]))
        self.specs = {"batch": self.spec}
        self.build = ["--build", CSC, "batch.cs"]

    def call(self, tool, *args, code=0):
        r = subprocess.run([sys.executable, "-B", TOOLS / (tool + "_evidence.py"),
                            "spec.json", *args], cwd=self.root, capture_output=True, timeout=75)
        self.assertEqual(r.returncode, code, (r.stdout, r.stderr))
        return r.stderr if code == 2 else json.loads(r.stdout)

    def capture(self, code=0, prior=None, oracle="reference.py", observer=None, receiver=None, handler=None):
        (self.root / "spec.json").write_text(json.dumps(self.specs))
        out = "again.json" if prior else "first.json"
        args = [*prior, "--reuse-build"] if prior else self.build
        approved = ["--oracle", oracle] if oracle else []
        if handler:
            approved.extend(["--handler", handler])
        if receiver:
            approved.extend(["--receiver", receiver])
        if observer:
            approved.extend(["--observer", observer])
        info = self.call("run", "batch", "--out", out, *args, *approved, "--", *self.spec["run"], code=code)
        if code == 2:
            return info
        pin = ["--results", out, "--trusted", info["sha256"]]
        self.row = json.loads((self.root / out).read_bytes())["batch"]
        self.record = self.row["execution"]
        report = self.call("check", *pin, "--show-work", code=code)
        self.assertEqual(report["complete"], code == 0)
        self.rows = report["work"].get("batch", [])
        return pin

    def verify_batch(self):
        pin = self.capture()
        old = self.record
        self.assertEqual([e["id"] for e in old["task_events"] if e["kind"] == "finish"], ["second", "first"])
        self.assertEqual([(r["type"], r["input"], r["expected"], r["result"]) for r in self.rows],
                         [("scale/3", "21", "63", "63"), ("scale/4", "22", "88", "88")])
        self.assertEqual({r["pid"] for r in self.rows}, {old["image"]["pid"]})
        self.capture(prior=pin)
        self.assertNotEqual(old["trace_id"], self.record["trace_id"])
        self.assertNotEqual(old["task_oracle"]["binding"], self.record["task_oracle"]["binding"])

    def test_framework(self):
        self.verify_batch()

    def test_sdk(self):
        tool = shutil.which("dotnet.exe")
        if not tool:
            self.skipTest("Requires .NET SDK")
        version = subprocess.run([tool, "--version"], cwd=self.root, capture_output=True)
        if version.returncode or int(version.stdout.split(b".")[0]) < 8:
            self.skipTest("Requires .NET SDK 8+")
        self.spec.update(framework="net%d.0" % int(version.stdout.split(b".")[0]),
                         build=["dotnet.exe", "batch.cs"])
        self.build = ["--build", tool, "batch.cs"]
        self.verify_batch()

    @unittest.skipUnless(CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
    def test_native(self):
        (self.root / "batch.cpp").write_text(NATIVE)
        self.spec.update(build=["cl.exe", "batch.cpp"], targets=["batch.cpp", "reference.py"])
        self.build = ["--build", CL, "batch.cpp"]
        self.verify_batch()

    def test_multiple_tasks_per_child_with_dll(self):
        self.source.write_text("""class Batch {
    static void Main() {
        OneStepEvidence.QueueTask("worker.exe", "first", "scale/2", "9");
        OneStepEvidence.QueueTask("worker.exe", "second", "scale/2", "12");
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe", "9 12");
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
        System.Console.WriteLine("OK");
    }
}""")
        (self.root / "worker.cs").write_text("""class Worker {
    static void Main() {
        OneStepEvidence.Executed();
        var args = System.Environment.GetCommandLineArgs();
        for (int i = 1; i <= 2; i++) {
            string id = i == 1 ? "first" : "second";
            OneStepEvidence.BeginTask(id, "scale/2", args[i]);
            OneStepEvidence.FinishTask(id, Demo.Maths.Double(int.Parse(args[i])).ToString());
        }
    }
}""")
        (self.root / "math.cs").write_text(LIB)
        self.spec["targets"].extend(["worker.cs", "math.cs"])
        self.spec["children"] = {"worker.exe": dict(sources=["worker.cs"], entry="Worker.Main()",
            modules={"math.dll": dict(sources=["math.cs"], functions=["Demo.Maths.Double(System.Int32)"])})}
        self.build.extend(["--child", "worker.exe", "worker.cs", "--module", "math.dll", "math.cs"])
        self.capture()
        self.assertEqual([row["result"] for row in self.rows], ["18", "24"])
        for row in self.rows:
            self.assertEqual(row["parent_pid"], row["producer_pid"])
            self.assertNotEqual(row["pid"], row["producer_pid"])
            self.assertEqual(row["argv"], ["9", "12"])
            self.assertIn("math.dll", self.record["children"][str(row["pid"])]["loaded"])

    def test_runtime_ids_and_types_on_parallel_threads(self):
        self.spec["tasks"] = dict(oracle="reference.py", min=4, max=4)
        self.source.write_text("""class Batch {
    static void Main() {
        var threads = new System.Threading.Thread[4];
        for (int i = 0; i < threads.Length; i++) {
            int factor = i + 2;
            string id = System.Guid.NewGuid().ToString();
            string type = "scale/" + factor;
            OneStepEvidence.QueueTask("batch.exe", id, type, "11");
            threads[i] = new System.Threading.Thread(() => {
                OneStepEvidence.BeginTask(id, type, "11");
                OneStepEvidence.FinishTask(id, (factor * 11).ToString());
            });
            threads[i].Start();
        }
        foreach (var t in threads) t.Join();
        System.Console.WriteLine("OK");
    }
}""")
        pin = self.capture()
        ids = {row["task"] for row in self.rows}
        self.assertEqual(len(ids), 4)
        self.assertEqual(sorted(row["result"] for row in self.rows), ["22", "33", "44", "55"])
        self.capture(prior=pin)
        self.assertTrue(ids.isdisjoint(row["task"] for row in self.rows))

    def test_unicode_empty_and_structured_payloads(self):
        self.reference.write_text("import json, sys\nprint(json.dumps({k:v['input'] for k,v in json.load(sys.stdin).items()}))")
        self.source.write_text(r'''class Batch {
    static void Main() {
        string input = "{\"label\":\"\uD55C \uAE00\"}";
        OneStepEvidence.QueueTask("batch.exe", "first", "echo", "");
        OneStepEvidence.BeginTask("first", "echo", "");
        OneStepEvidence.FinishTask("first", "");
        OneStepEvidence.QueueTask("batch.exe", "second", "echo", input);
        OneStepEvidence.BeginTask("second", "echo", input);
        OneStepEvidence.FinishTask("second", input);
        System.Console.WriteLine("OK");
    }
}''')
        self.capture()
        self.assertEqual(self.rows[0]["result"], "")
        self.assertEqual(json.loads(self.rows[1]["result"]), {"label": "한 글"})

    def test_swapped_results_block_consumer(self):
        self.source.write_text(BATCH.replace('"second", b.', '"second", a.').replace('"first", a.', '"first", b.'))
        self.specs["next"] = dict(self.spec, depends_on=["batch"])
        pin = self.capture(code=1)
        self.assertEqual(self.row["status"], "FAIL")
        self.assertIn("independent expectation", self.row["reason"])
        self.assertFalse(self.rows)
        self.assertFalse(self.call("check", *pin, "--before", "next", code=1)["ready"])

    def test_received_input_mismatch(self):
        self.source.write_text(BATCH.replace('BeginTask("first", type, args[0])', 'BeginTask("first", type, "22")'))
        self.capture(code=1)
        self.assertEqual(self.row["status"], "FAIL")
        self.assertNotIn("task_oracle", self.record)

    def test_unknown_type(self):
        self.source.write_text(BATCH.replace('"scale/" + factor', '"unknown/" + factor'))
        self.capture(code=1)
        self.assertEqual(self.row["status"], "BLOCKED")
        self.assertIn("no independent expectation", self.row["reason"])

    def test_omitted_completion(self):
        self.source.write_text(BATCH.replace('OneStepEvidence.FinishTask("first", a.ToString());', ''))
        self.capture(code=1)
        self.assertIn("missing start or completion", self.row["reason"])

    def test_duplicate_assignment(self):
        self.source.write_text(BATCH.replace('"second"', '"first"'))
        self.capture(code=1)
        self.assertIn("duplicate", self.row["reason"])

    def test_oracle_requires_explicit_authorization(self):
        for name in [None, "unrelated.py"]:
            self.assertIn(b"--oracle", self.capture(code=2, oracle=name))
        self.assertFalse((self.root / "batch.exe").exists())

    def test_oracle_sees_only_requests_and_audit_never_runs_it(self):
        marker = self.root / "calls"
        self.reference.write_text(ORACLE.replace("requests = json.load(sys.stdin)",
            f'open({str(marker)!r}, "a").write("1")\nrequests = json.load(sys.stdin)\n'
            'assert all(set(v) == {"type", "input"} for v in requests.values())'))
        pin = self.capture()
        self.call("check", *pin)
        self.assertEqual(marker.read_text(), "1")
        self.reference.write_text(ORACLE)
        self.call("check", *pin, code=1)
        self.capture(code=2, prior=pin)

    def test_partial_oracle_response(self):
        self.reference.write_text('print(\'{"first":"63"}\')')
        self.capture(code=1)
        self.assertIn("exactly", self.row["reason"])

    def test_mixed_evidence_rejected(self):
        self.capture()
        for case in ("pid", "trace", "argv", "oracle", "result", "missing", "order", "extra", "input"):
            with self.subTest(case=case):
                row = copy.deepcopy(self.row)
                record = row["execution"]
                events = record["task_events"]
                if case == "pid":
                    events[-1]["pid"] += 1
                elif case == "trace":
                    events[0]["trace_id"] = "elsewhere"
                elif case == "argv":
                    events[1]["argv"] = ["20"]
                elif case == "oracle":
                    record["task_oracle"]["binding"]["run_id"] = "older"
                elif case == "result":
                    events[-1]["value"] = "64"
                elif case == "missing":
                    events.pop()
                elif case == "order":
                    events.reverse()
                elif case == "input":
                    events[0]["input"] = events[1]["input"] = "22"
                else:
                    events.append(events[-1])
                raw = json.dumps({"batch":row}).encode()
                (self.root / "mixed.json").write_bytes(raw)
                self.call("check", "--results", "mixed.json", "--trusted", hashlib.sha256(raw).hexdigest(), code=1)


if __name__ == "__main__":
    unittest.main()
