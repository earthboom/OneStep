"""Dynamic worker arguments and results via the Windows runner and read-only audit."""
import copy
import hashlib
import json
import os
import unittest
from unittest.mock import patch

import test_child_evidence as child


PARENT = r"""class Parent {
    static void Start(string id, string args) {
        OneStepEvidence.Dispatch("worker.exe", id);
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe", id + " " + args);
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
    }
    static void Main() {
        Start("A", "21 \"north lane\" \"\"");
        Start("B", "32 south");
        if (System.Environment.GetEnvironmentVariable("EXTRA_JOB") == "1")
            Start("C", "9");
        System.Console.WriteLine("OK");
    }
}"""
WORKER = """class Worker {
    static void Main() {
        OneStepEvidence.Begin();
        OneStepEvidence.Executed();
        string[] argv = System.Environment.GetCommandLineArgs();
        int answer = Demo.Maths.Double(int.Parse(argv[2]));
        OneStepEvidence.Result(answer.ToString(System.Globalization.CultureInfo.InvariantCulture));
    }
}"""
NATIVE_PARENT = r"""#include <onestep_module.h>
static void start(const wchar_t *id, const wchar_t *args) {
    STARTUPINFOW startup = { sizeof(startup) };
    PROCESS_INFORMATION info = {};
    wchar_t line[256];
    swprintf_s(line, L"worker.exe %ls %ls", id, args);
    ONESTEP_DISPATCH(L"worker.exe", id);
    if (!CreateProcessW(L"worker.exe", line, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &info)) exit(1);
    CloseHandle(info.hThread);
    CloseHandle(info.hProcess);
}
int main() {
    start(L"A", L"21 \"north lane\" \"\"");
    start(L"B", L"32 south");
    if (GetEnvironmentVariableW(L"EXTRA_JOB", NULL, 0)) start(L"C", L"9");
    puts("OK");
}"""
NATIVE_WORKER = r"""#include <onestep_module.h>
int wmain(int argc, wchar_t **argv) {
    ONESTEP_BEGIN();
    ONESTEP_EXECUTED();
    HMODULE lib = LoadLibraryW(L"math.dll");
    if (!lib) return 1;
    ONESTEP_LOADED(lib);
    auto compute = (int (*)(int))GetProcAddress(lib, "Compute");
    if (!compute) return 2;
    int answer = compute(_wtoi(argv[2]));
    wchar_t value[32];
    swprintf_s(value, L"%d", answer);
    ONESTEP_RESULT(value);
    return 0;
}"""
WORK = dict(min=2, required=["A", "B"], cases={
    "A": dict(args=["21", "north lane", ""], expected="42"),
    "B": dict(args=["32", "south"], expected="64"),
    "C": dict(args=["9"], expected="18")
})


@unittest.skipUnless(os.name == "nt" and child.CSC.is_file(), "Requires Windows C# compiler")
class DynamicWork(unittest.TestCase):
    def setUp(self):
        self.case = c = child.ChildEvidence()
        self.addCleanup(c.doCleanups)
        c.setUp()
        c.spec["expected"] = "OK"
        c.child["work"] = copy.deepcopy(WORK)
        c.parent.write_text(PARENT)
        c.worker.write_text(WORKER)
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("EXTRA_JOB", None)

    def check_jobs(self, expected):
        record = self.case.record
        self.assertEqual(len(record["children"]), expected)
        values = {}
        for event in record["work_events"]:
            self.assertEqual(record["trace_id"], event["trace_id"])
            if event["kind"] == "dispatch":
                self.assertEqual(event["pid"], record["image"]["pid"])
                continue
            pid = event["pid"]
            self.assertEqual(record["children"][str(pid)]["loaded"]["math.dll"]["pid"], pid)
            if event["kind"] == "begin":
                values[pid] = event["argv"]
            else:
                key, *args = values[pid]
                self.assertEqual(args, WORK["cases"][key]["args"])
                self.assertEqual(event["value"], WORK["cases"][key]["expected"])
        self.assertEqual({v[0] for v in values.values()}, set("ABC"[:expected]))

    def run_variable(self):
        pin = self.case.capture()
        self.check_jobs(2)
        report = self.case.call("check", *pin, "--show-work")["work"]["family"]
        self.assertEqual({r["task"]: r["result"] for r in report}, {"A": "42", "B": "64"})
        self.assertEqual(len({r["pid"] for r in report}), 2)
        self.assertEqual({r["parent_pid"] for r in report}, {self.case.record["image"]["pid"]})
        old = self.case.record["trace_id"]
        os.environ["EXTRA_JOB"] = "1"
        self.case.capture(prior=pin)
        self.check_jobs(3)
        self.assertNotEqual(self.case.record["trace_id"], old)

    def test_same_build_different_runtime_work(self):
        self.run_variable()

    def test_sdk(self):
        self.case.use_sdk()
        self.run_variable()

    @unittest.skipUnless(child.CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
    def test_native(self):
        c = self.case
        c.compiler = child.CL
        c.spec.update(build=["cl.exe", "parent.cpp"], targets=["parent.cpp", "worker.cpp", "math.cpp"])
        c.child.update(entry="wmain", sources=["worker.cpp"],
                       modules={"math.dll": dict(sources=["math.cpp"], functions=["Compute"])})
        (c.root / "math.cpp").write_text(child.PLUGIN)
        (c.root / "parent.cpp").write_text(NATIVE_PARENT)
        (c.root / "worker.cpp").write_text(NATIVE_WORKER)
        self.run_variable()

    def test_wrong_args_same_result(self):
        c = self.case
        c.parent.write_text(PARENT.replace("north lane", "north side"))
        c.capture(code=1)
        self.assertIn("argument mismatch", c.row["reason"])
        self.assertEqual(c.row["status"], "FAIL")

    def test_swapped_results_same_total_and_stdout_block_next_step(self):
        c = self.case
        c.specs["next"] = dict(c.spec, depends_on=["family"])
        c.worker.write_text(WORKER.replace("answer.ToString", "(106 - answer).ToString"))
        pin = c.capture(code=1)
        self.assertEqual(c.row["status"], "FAIL")
        self.assertEqual(c.row["observed"], "OK")
        self.assertIn("result mismatch", c.row["reason"])
        self.assertEqual(c.call("check", *pin, "--show-work", code=1)["work"], {})
        self.assertFalse(c.call("check", *pin, "--before", "next", code=1)["ready"])

    def test_missing_result(self):
        c = self.case
        c.worker.write_text(WORKER.replace("OneStepEvidence.Result", 'if (argv[1] != "B") OneStepEvidence.Result'))
        c.capture(code=1)
        self.assertIn("missing work result", c.row["reason"])

    def test_duplicate_dispatch(self):
        c = self.case
        c.parent.write_text(PARENT.replace('Start("B", "32 south");', 'Start("A", "32 south");'))
        c.capture(code=1)
        self.assertIn("duplicate dispatch", c.row["reason"])

    def test_required_task_missing_within_bounds(self):
        c = self.case
        c.parent.write_text(PARENT.replace('Start("B", "32 south");', 'Start("C", "9");'))
        c.capture(code=1)
        self.assertIn("coverage", c.row["reason"])

    def test_missing_worker(self):
        c = self.case
        c.parent.write_text(PARENT.replace("var start =", 'if (id == "B") return; var start ='))
        c.capture(code=1)
        self.assertIn("dispatched 2, observed 1", c.row["reason"])

    def test_parent_cannot_report_after_worker(self):
        c = self.case
        dispatch = 'OneStepEvidence.Dispatch("worker.exe", id);'
        c.parent.write_text(PARENT.replace(dispatch, "").replace("Process.Start(start);",
                           "Process.Start(start).WaitForExit(); " + dispatch))
        c.capture(code=1)
        self.assertIn("not dispatched before", c.row["reason"])

    def test_repeated_parents_have_independent_work(self):
        c = self.case
        leaf = copy.deepcopy(c.child)
        leaf.update(sources=["leaf.cs"], entry="Leaf.Main()")
        (c.root / "leaf.cs").write_text(WORKER.replace("class Worker", "class Leaf"))
        c.spec["targets"].append("leaf.cs")
        c.child.pop("work")
        c.child.pop("modules")
        c.child.update(count=2, children={"leaf.exe": leaf})
        c.parent.write_text(child.TREE_PARENT.replace("WriteLine(42)", 'WriteLine("OK")'))
        c.worker.write_text(PARENT.replace("Parent", "Worker").replace("worker.exe", "leaf.exe")
                            .replace('System.Console.WriteLine("OK");', 'OneStepEvidence.Executed();'))
        c.capture()
        self.assertEqual(len(c.record["children"]), 6)
        self.assertEqual(len(c.record["work_events"]), 12)

    def test_mixed_events_rejected_even_with_new_file_digest(self):
        c = self.case
        c.capture()
        for case in ("trace", "args", "parent", "duplicate", "extra", "swapped", "late"):
            with self.subTest(case=case):
                row = copy.deepcopy(c.row)
                events = row["execution"]["work_events"]
                a, b = [e for e in events if e["kind"] == "result"]
                start = next(e for e in events if e["kind"] == "begin")
                if case == "trace":
                    a["trace_id"] = "other"
                elif case == "args":
                    start["argv"].append("")
                elif case == "parent":
                    events[0]["pid"] = a["pid"]
                elif case == "duplicate":
                    events.append(a)
                elif case == "extra":
                    events.append(dict(a, pid=999999999))
                elif case == "swapped":
                    a["pid"], b["pid"] = b["pid"], a["pid"]
                else:
                    events.append(events.pop(0))
                raw = json.dumps({"family": row}).encode()
                (c.root / "mixed.json").write_bytes(raw)
                c.call("check", "--results", "mixed.json", "--trusted", hashlib.sha256(raw).hexdigest(), code=1)

    def test_empty_schedule_requires_explicit_opt_in(self):
        c = self.case
        c.child["work"].update(min=0, required=[])
        c.parent.write_text('class Parent { static void Main(){ System.Console.WriteLine("OK"); } }')
        pin = c.capture()
        self.assertEqual(c.call("check", *pin, "--show-work")["work"]["family"], [])

    def test_wrong_argv_id_cannot_reuse_another_dispatch(self):
        c = self.case
        c.parent.write_text(PARENT.replace('id + " " + args', '"A " + args'))
        c.capture(code=1)
        self.assertEqual(c.row["status"], "BLOCKED")
        self.assertIn("repeated task ID", c.row["reason"])

    def test_missing_begin(self):
        c = self.case
        c.worker.write_text(WORKER.replace("OneStepEvidence.Begin();", ""))
        c.capture(code=1)
        self.assertIn("missing work arguments", c.row["reason"])

    def test_invalid_contracts(self):
        c = self.case
        for bad in [dict(min=True), dict(min=-1), dict(max=1), dict(required=["other"]),
                    dict(cases={}), dict(cases={"A": dict(args=[12], expected="ok")})]:
            c.child["work"] = dict(WORK, **bad)
            c.capture(code=2)
        c.child.update(work=WORK, count=2)
        self.assertIn(b"fixed count", c.capture(code=2))


if __name__ == "__main__":
    unittest.main()
