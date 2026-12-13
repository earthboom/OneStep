"""Windows end-to-end checks for child build, attribution and shutdown."""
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
from test_module_evidence import CL, PLUGIN


TOOLS = Path(__file__).resolve().parent
PARENT = """class Parent {
    static void Main() {
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe");
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
        System.Console.WriteLine(42);
    }
}"""
WORKER = """class Worker {
    static int Main() {
        OneStepEvidence.Executed();
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}"""
NATIVE_LAUNCH = """#include <onestep_module.h>
static int spawn(const char *exe, int id, int i) {
    STARTUPINFOA start = {sizeof(start)};
    PROCESS_INFORMATION pi = {};
    char line[96];
    sprintf_s(line, "%s %d %d", exe, id, i);
    if (!CreateProcessA(exe, line, NULL, NULL, FALSE, 0, NULL, NULL, &start, &pi)) return 1;
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}"""
NATIVE_PARENT = NATIVE_LAUNCH + """
int main() {
    for (int i = 0; i < 2; ++i) if (spawn("worker.exe", i, 0)) return 1;
    puts("42");
    return 0;
}"""
NATIVE_WORKER = NATIVE_LAUNCH + """
int main(int argc, char **argv) {
    int id = atoi(argv[1]);
    for (int i = 0; i < 2; ++i) if (spawn("leaf.exe", id, i)) return 1;
    ONESTEP_EXECUTED();
    HMODULE lib = LoadLibraryA("math.dll");
    if (!lib) return 1;
    ONESTEP_LOADED(lib);
    auto compute = (int (*)(int))GetProcAddress(lib, "Compute");
    return compute && compute(21) == 42 ? 0 : 2;
}"""
NATIVE_LEAF = """#include <onestep_module.h>
int main(int argc, char **argv) {
    ONESTEP_EXECUTED();
    HMODULE lib = LoadLibraryA("math.dll");
    if (!lib) return 1;
    ONESTEP_LOADED(lib);
    auto compute = (int (*)(int))GetProcAddress(lib, "Compute");
    return compute && compute(21) == 42 ? 0 : 2;
}"""
TREE_PARENT = """class Parent {
    static void Main() {
        for (int i = 0; i < 2; i++) {
            var start = new System.Diagnostics.ProcessStartInfo("worker.exe", i.ToString());
            start.UseShellExecute = false;
            System.Diagnostics.Process.Start(start);
        }
        System.Console.WriteLine(42);
    }
}"""
TREE_WORKER = """class Worker {
    static int Main() {
        string id = System.Environment.GetCommandLineArgs()[1];
        for (int i = 0; i < 2; i++) {
            var start = new System.Diagnostics.ProcessStartInfo("leaf.exe", id + " " + i);
            start.UseShellExecute = false;
            System.Diagnostics.Process.Start(start);
        }
        OneStepEvidence.Executed();
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}"""
TREE_LEAF = """class Leaf {
    static int Main() {
        OneStepEvidence.Executed();
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}"""
START = "System.Diagnostics.Process.Start(start);"
CALL = "Demo.Maths.Double(21) == 42 ? 0 : 1"
SPEC = {
    "family": dict(source="Calculation contract", check="Run Double in worker", expected="42",
                   targets=["parent.cs", "worker.cs", "math.cs"], build=["csc.exe", "parent.cs"],
                   run=["parent.exe"], children={
                       "worker.exe": dict(sources=["worker.cs"], entry="Worker.Main()", modules={
                           "math.dll": dict(sources=["math.cs"], functions=["Demo.Maths.Double(System.Int32)"])
                       })
                   })
}


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Requires Windows Framework compiler")
class ChildEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="child check ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.specs = copy.deepcopy(SPEC)
        self.spec = self.specs["family"]
        self.child = self.spec["children"]["worker.exe"]
        self.compiler = CSC
        self.parent = self.root / "parent.cs"
        self.parent.write_text(PARENT)
        self.worker = self.root / "worker.cs"
        self.worker.write_text(WORKER)
        (self.root / "math.cs").write_text(LIB)

    def call(self, tool, *args, code=0):
        r = subprocess.run([sys.executable, "-B", TOOLS / (tool + "_evidence.py"), "family.json", *args],
                           cwd=self.root, capture_output=True, timeout=70)
        self.assertEqual(r.returncode, code, (r.stdout, r.stderr))
        return r.stderr if code == 2 else json.loads(r.stdout)

    def capture(self, code=0, prior=None, timeout=20):
        (self.root / "family.json").write_text(json.dumps(self.specs))
        args = ["--build", self.compiler, *self.spec["build"][1:]]
        modules = dict(self.spec.get("modules", {}))
        pending = list(self.spec["children"].items())
        seen = set()
        while pending:
            name, child = pending.pop()
            if name not in seen:
                args.extend(["--child", name, *child["sources"]])
                seen.add(name)
            modules.update(child.get("modules", {}))
            pending.extend(child.get("children", {}).items())
        for name, mod in modules.items():
            args.extend(["--module", name, *mod["sources"]])
        if prior:
            args = [*prior, "--reuse-build"]
        out = "again.json" if prior else "first.json"
        info = self.call("run", "family", "--out", out, "--timeout", str(timeout), *args,
                         "--", "parent.exe", code=code)
        if code == 2:
            return info
        pin = ["--results", out, "--trusted", info["sha256"]]
        self.assertEqual(self.call("check", *pin, code=code)["complete"], code == 0)
        self.row = json.loads((self.root / out).read_bytes())["family"]
        self.record = self.row["execution"]
        return pin

    def tree(self):
        self.parent.write_text(TREE_PARENT)
        self.worker.write_text(TREE_WORKER)
        self.leaf = self.root / "leaf.cs"
        self.leaf.write_text(TREE_LEAF)
        self.spec["targets"].append("leaf.cs")
        self.child.update(count=2, children={
            "leaf.exe": dict(sources=["leaf.cs"], entry="Leaf.Main()", count=2,
                             modules=copy.deepcopy(self.child["modules"]))
        })

    def check_tree(self, dll="math.dll"):
        record = self.record
        self.assertEqual(record["process_count"], 7)
        self.assertEqual(set(record["child_builds"]), {"worker.exe", "leaf.exe"})
        items = record["children"]
        self.assertEqual(len(items), 6)
        root_pid = record["image"]["pid"]
        workers = [int(k) for k, v in items.items() if v["exe"] == "worker.exe"]
        self.assertEqual(len(workers), 2)
        self.assertEqual(sorted(i["parent_pid"] for i in items.values()),
                         sorted([root_pid, *workers] * 2))
        for key, item in items.items():
            name = item["exe"]
            image = item["image"]
            self.assertEqual(str(image["pid"]), key)
            self.assertEqual(image["sha256"], hashlib.sha256((self.root / name).read_bytes()).hexdigest())
            self.assertEqual(item["parent_pid"] == root_pid, name == "worker.exe")
            self.assertEqual(item["trace_id"], record["trace_id"])
            self.assertEqual(item["exit"], 0)
            module = item["loaded"][dll]
            self.assertEqual(module["pid"], image["pid"])
            self.assertEqual(module["sha256"], hashlib.sha256((self.root / dll).read_bytes()).hexdigest())
            self.assertTrue(module["functions"])

    def test_two_by_two_and_reuse(self):
        self.tree()
        pin = self.capture()
        self.check_tree()
        first = self.record
        self.capture(prior=pin)
        self.check_tree()
        self.assertNotEqual(first["trace_id"], self.record["trace_id"])
        for name in ["leaf.cs", "leaf.exe", "math.dll"]:
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                self.call("check", *pin, code=1)
                path.write_bytes(original)

    def test_wrong_distribution_despite_correct_total(self):
        self.tree()
        self.worker.write_text(TREE_WORKER.replace("i < 2", 'i < (id == "0" ? 3 : 1)'))
        self.capture(code=1)
        self.assertEqual(self.record["process_count"], 7)
        self.assertIn("expected 2 x leaf.exe", self.row["reason"])

    def test_one_missing_call_blocks_consumer(self):
        self.tree()
        self.specs["next"] = dict(self.spec, depends_on=["family"])
        self.leaf.write_text(TREE_LEAF.replace("return Demo.", """
        var args = System.Environment.GetCommandLineArgs();
        if (args[1] == "1" && args[2] == "0") return 0;
        return Demo."""))
        pin = self.capture(code=1)
        self.assertFalse(self.call("check", *pin, "--before", "next", code=1)["ready"])
        self.assertEqual(self.row["status"], "BLOCKED")
        skipped = [pid for pid, item in self.record["children"].items()
                   if not item["loaded"]["math.dll"]["functions"]]
        self.assertEqual(len(skipped), 1)
        self.assertIn("PID " + skipped[0], self.row["reason"])

    def test_one_failed_grandchild(self):
        self.tree()
        self.leaf.write_text(TREE_LEAF.replace("return Demo.", """
        var args = System.Environment.GetCommandLineArgs();
        if (args[1] == "0" && args[2] == "1") return 9;
        return Demo."""))
        self.capture(code=1)
        self.assertEqual(self.row["status"], "FAIL")
        self.assertIn("leaf.exe PID", self.row["reason"])
        self.assertEqual(sum(i["exit"] == 9 for i in self.record["children"].values()), 1)

    def test_unexpected_or_missing_repetition(self):
        self.child["count"] = 2
        self.capture(code=1)
        self.assertIn("expected 2 x worker.exe, observed 1", self.row["reason"])

    def test_sequential_excess(self):
        self.child["count"] = 2
        self.parent.write_text(PARENT.replace(START, "for (int i=0;i<3;i++) System.Diagnostics.Process.Start(start).WaitForExit();"))
        self.capture(code=1)
        self.assertIn("expected 2 x worker.exe, observed 3", self.row["reason"])

    def test_same_binary_at_two_levels_parent_reports_last(self):
        self.child["children"] = {"worker.exe": dict(self.child, count=2)}
        self.worker.write_text(WORKER.replace("OneStepEvidence.Executed();", """
        if (System.Environment.GetCommandLineArgs().Length == 1) {
            var s = new System.Diagnostics.ProcessStartInfo("worker.exe", "nested");
            s.UseShellExecute = false;
            for (int i=0;i<2;i++) System.Diagnostics.Process.Start(s).WaitForExit();
        }
        OneStepEvidence.Executed();"""))
        self.capture()
        self.assertEqual(len(self.record["child_builds"]), 1)
        self.assertEqual(len(self.record["children"]), 3)
        self.assertEqual(len({v["parent_pid"] for v in self.record["children"].values()}), 2)

    def test_leaf_only_library_and_stale_reuse(self):
        self.tree()
        del self.child["modules"]
        self.worker.write_text(TREE_WORKER.replace(CALL, "0"))
        pin = self.capture()
        self.assertEqual(len(self.record["modules"]), 1)
        for name in ("leaf.cs", "leaf.exe", "math.cs", "math.dll"):
            path = self.root / name
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            self.capture(code=2, prior=pin)
            path.write_bytes(original)

    def test_bad_counts_and_duplicate_recipes(self):
        self.tree()
        leaf = self.child["children"]["leaf.exe"]
        for count in [0, -1, True, 1.5, "2", None]:
            leaf["count"] = count
            self.assertIn(b"positive integer count", self.capture(code=2))
        leaf["count"] = 1
        self.spec["children"]["leaf.exe"] = dict(leaf, sources=["worker.cs"])
        self.assertIn(b"Conflicting build sources", self.capture(code=2))
        del self.spec["children"]["leaf.exe"]
        leaf["modules"]["math.dll"]["sources"] = ["leaf.cs"]
        self.assertIn(b"Conflicting build sources", self.capture(code=2))

    def test_mixed_instance_records_and_disconnected_branch(self):
        self.tree()
        self.capture()
        for case in ("pid", "parent", "dll", "trace", "cycle", "branch", "count"):
            with self.subTest(case=case):
                row = copy.deepcopy(self.row)
                record = row["execution"]
                items = record["children"]
                a, b, *_ = [v for v in items.values() if v["exe"] == "leaf.exe"]
                if case == "pid":
                    a["image"]["pid"] = b["image"]["pid"]
                elif case == "parent":
                    a["parent_pid"] = record["image"]["pid"]
                elif case == "dll":
                    a["loaded"] = b["loaded"]
                elif case == "trace":
                    a["trace_id"] = "earlier"
                elif case == "count":
                    record["process_count"] += 1
                else:
                    orphan = copy.deepcopy(a)
                    orphan["image"]["pid"] = 999999999
                    orphan["parent_pid"] = 999999998
                    items["999999999"] = orphan
                    record["process_count"] += 1
                    if case == "cycle":
                        other = copy.deepcopy(orphan)
                        other["image"]["pid"] = 999999998
                        other["parent_pid"] = 999999999
                        items["999999998"] = other
                        record["process_count"] += 1
                raw = json.dumps({"family": row}).encode()
                (self.root / "mixed.json").write_bytes(raw)
                self.call("check", "--results", "mixed.json", "--trusted", hashlib.sha256(raw).hexdigest(), code=1)

    def test_worker_outlives_parent_and_reruns(self):
        self.worker.write_text(WORKER.replace("OneStepEvidence.Executed();",
                                             "System.Threading.Thread.Sleep(200); OneStepEvidence.Executed();"))
        pin = self.capture()
        first = self.record
        self.capture(prior=pin)
        self.assertNotEqual(first["trace_id"], self.record["trace_id"])
        for item in (first, self.record):
            worker = item["children"]["worker.exe"]
            self.assertEqual(worker["parent_pid"], item["image"]["pid"])
            self.assertEqual(worker["loaded"]["math.dll"]["pid"], worker["image"]["pid"])
            self.assertEqual(worker["image"]["sha256"], hashlib.sha256((self.root / "worker.exe").read_bytes()).hexdigest())
            self.assertEqual(item["process_count"], 2)

    def test_absent_child_blocks_next_step(self):
        self.parent.write_text(PARENT.replace(START, ""))
        self.specs["next"] = dict(self.spec, depends_on=["family"])
        pin = self.capture(code=1)
        self.assertEqual(self.row["status"], "BLOCKED")
        self.assertFalse(self.call("check", *pin, "--before", "next", code=1)["ready"])

    def test_parent_cannot_supply_child_call(self):
        self.spec["modules"] = self.child["modules"]
        self.parent.write_text(PARENT.replace(START, "Demo.Maths.Double(21); " + START))
        self.worker.write_text(WORKER.replace(CALL, "0"))
        self.capture(code=1)
        self.assertTrue(self.record["loaded"]["math.dll"]["functions"])
        self.assertIn("worker.exe: math.dll: loaded, execution unverified", self.row["reason"])

    def test_dll_call_cannot_replace_worker_checkpoint(self):
        self.worker.write_text(WORKER.replace("OneStepEvidence.Executed();", ""))
        self.capture(code=1)
        self.assertIn("worker.exe: entry checkpoint unverified", self.row["reason"])

    def test_child_exit_even_when_parent_reports_success(self):
        self.worker.write_text(WORKER.replace("? 0", "? 7"))
        self.capture(code=1)
        self.assertEqual(self.record["children"]["worker.exe"]["exit"], 7)
        self.assertEqual(self.record["exit"], 0)
        self.assertEqual(self.row["status"], "FAIL")

    def test_distinct_workers_share_one_build(self):
        self.spec["children"]["other.exe"] = self.child
        self.parent.write_text(PARENT.replace(START, START + ' start.FileName="other.exe"; ' + START))
        self.capture()
        children = self.record["children"]
        self.assertEqual(len({v["image"]["pid"] for v in children.values()}), 2)
        self.assertEqual(len(self.record["modules"]), 1)

    def test_binary_without_modules(self):
        del self.child["modules"]
        self.worker.write_text("class Worker { static void Main() { OneStepEvidence.Executed(); } }")
        self.capture()

    def test_repeated_child_disallowed(self):
        self.parent.write_text(PARENT.replace(START, START + " " + START))
        self.assertIn(b"repeated child", self.capture(code=2))

    def test_unreported_second_process_blocks(self):
        self.parent.write_text(PARENT.replace(START, START + ' start.Arguments="silent"; ' + START))
        self.worker.write_text(WORKER.replace("OneStepEvidence.Executed();",
            "if (System.Environment.GetCommandLineArgs().Length > 1) return 0; OneStepEvidence.Executed();"))
        self.capture(code=1)
        self.assertIn("process count", self.row["reason"])

    def test_copied_child_rejected(self):
        self.parent.write_text(PARENT.replace(START,
            'System.IO.File.Copy("worker.exe","copy.exe"); start.FileName="copy.exe"; ' + START))
        self.assertIn(b"child image", self.capture(code=2))
        self.assertEqual((self.root / "worker.exe").read_bytes(), (self.root / "copy.exe").read_bytes())

    def test_worker_cannot_load_a_byte_identical_dll_copy(self):
        self.worker.write_text("""class Worker {
    static void Main() {
        OneStepEvidence.Executed();
        System.IO.File.Copy("math.dll", "copy.dll");
        var assembly = System.Reflection.Assembly.LoadFile(System.IO.Path.GetFullPath("copy.dll"));
        assembly.GetType("Demo.Maths").GetMethod("Double").Invoke(null, new object[]{21});
    }
}""")
        self.assertIn(b"Unexpected module image", self.capture(code=2))
        self.assertEqual((self.root / "math.dll").read_bytes(), (self.root / "copy.dll").read_bytes())

    def test_sibling_cannot_supply_the_required_call(self):
        self.spec["children"]["other.exe"] = self.child
        self.parent.write_text(PARENT.replace(START, START + ' start.FileName="other.exe"; ' + START))
        self.worker.write_text(WORKER.replace("return Demo.",
            'if (System.Reflection.Assembly.GetExecutingAssembly().GetName().Name == "other") return 0; return Demo.'))
        self.capture(code=1)
        self.assertIn("other.exe: math.dll: loaded, execution unverified", self.row["reason"])
        self.assertTrue(self.record["children"]["worker.exe"]["loaded"]["math.dll"]["functions"])

    def test_grandchild_cannot_pose_as_direct_child(self):
        self.worker.write_text(WORKER.replace("OneStepEvidence.Executed();", """
            if (System.Environment.GetCommandLineArgs().Length == 1) {
                var p = new System.Diagnostics.ProcessStartInfo("worker.exe", "nested");
                p.UseShellExecute = false;
                System.Diagnostics.Process.Start(p);
                return 0;
            }
            OneStepEvidence.Executed();"""))
        self.assertIn(b"direct child", self.capture(code=2))

    def test_child_timeout(self):
        self.worker.write_text(WORKER.replace("OneStepEvidence.Executed();",
            "OneStepEvidence.Executed(); System.Threading.Thread.Sleep(30000);"))
        self.assertIn(b"timed out", self.capture(code=2, timeout=2))
        self.assertFalse((self.root / "first.json").exists())

    def test_stale_sources_and_products(self):
        pin = self.capture()
        for name in ("worker.cs", "math.cs", "worker.exe", "math.dll"):
            with self.subTest(name=name):
                path = self.root / name
                data = path.read_bytes()
                path.write_bytes(data + b" ")
                self.call("check", *pin, code=1)
                self.capture(code=2, prior=pin)
                path.write_bytes(data)

    def test_mixed_receipts_rejected(self):
        self.capture()
        for field in ("parent_pid", "trace_id", "exit", "image", "loaded"):
            with self.subTest(field=field):
                row = copy.deepcopy(self.row)
                record = row["execution"]
                worker = record["children"]["worker.exe"]
                if field == "loaded":
                    worker["loaded"]["math.dll"]["pid"] = record["image"]["pid"]
                elif field == "image":
                    worker["image"]["pid"] = record["image"]["pid"]
                else:
                    worker[field] = "changed"
                raw = json.dumps({"family": row}).encode()
                (self.root / "mixed.json").write_bytes(raw)
                self.call("check", "--results", "mixed.json", "--trusted", hashlib.sha256(raw).hexdigest(), code=1)

    def test_explicit_child_recipe_and_output_collisions(self):
        (self.root / "family.json").write_text(json.dumps(self.specs))
        self.assertIn(b"--child", self.call("run", "family", "--out", "out.json", "--build", CSC, "parent.cs",
                                           "--module", "math.dll", "math.cs", "--", "parent.exe", code=2))
        for name in ["../worker.exe", "parent.exe", "worker.dll"]:
            self.spec["children"] = {name: self.child}
            self.assertIn(b"path", self.capture(code=2))

    @unittest.skipUnless(CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
    def test_native_tree(self):
        self.compiler = CL
        self.spec.update(build=["cl.exe", "parent.cpp"],
                         targets=["parent.cpp", "worker.cpp", "leaf.cpp", "math.cpp"])
        dll = {"math.dll": dict(sources=["math.cpp"], functions=["Compute"])}
        self.child.update(entry="main", sources=["worker.cpp"], count=2, modules=dll, children={
            "leaf.exe": dict(entry="main", sources=["leaf.cpp"], count=2, modules=dll)
        })
        for name, src in (("parent", NATIVE_PARENT), ("worker", NATIVE_WORKER),
                          ("leaf", NATIVE_LEAF), ("math", PLUGIN)):
            (self.root / (name + ".cpp")).write_text(src)
        self.capture()
        self.check_tree()

    def use_sdk(self):
        self.compiler = shutil.which("dotnet.exe")
        if not self.compiler:
            self.skipTest("Requires Windows SDK")
        version = subprocess.run([self.compiler, "--version"], capture_output=True, cwd=self.root)
        if version.returncode or int(version.stdout.split(b".")[0]) < 8:
            self.skipTest("Requires SDK 8+")
        self.spec.update(build=["dotnet.exe", "parent.cs"],
                         framework="net%d.0" % int(version.stdout.split(b".")[0]))

    def test_sdk_tree(self):
        self.use_sdk()
        self.tree()
        self.capture()
        self.check_tree()
        for item in self.record["children"].values():
            host = Path(item["exe"]).with_suffix(".dll").name
            self.assertEqual(item["loaded"][host]["pid"], item["image"]["pid"])
            build = self.record["child_builds"][item["exe"]]["runtime_files"][host]
            self.assertEqual(item["loaded"][host]["mvid"], build["mvid"])

    def test_sdk_entry_assembly_and_runtime_files(self):
        self.use_sdk()
        pin = self.capture()
        self.capture(prior=pin)
        worker = self.record["children"]["worker.exe"]
        self.assertEqual(worker["loaded"]["worker.dll"]["functions"], ["Worker.Main()"])
        (self.root / "worker.runtimeconfig.json").write_text("{}")
        self.call("check", *pin, code=1)

    @unittest.skipUnless(CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
    def test_native_child_and_dll(self):
        self.compiler = CL
        self.spec.update(build=["cl.exe", "parent.cpp"], targets=["parent.cpp", "worker.cpp", "math.cpp"])
        self.child.update(entry="main", sources=["worker.cpp"],
                          modules={"math.dll": dict(sources=["math.cpp"], functions=["Compute"])})
        (self.root / "math.cpp").write_text(PLUGIN)
        (self.root / "parent.cpp").write_text("""#include <onestep_module.h>
int main() {
    STARTUPINFOA start = {sizeof(start)};
    PROCESS_INFORMATION pi = {};
    if (!CreateProcessA("worker.exe", NULL, NULL, NULL, FALSE, 0, NULL, NULL, &start, &pi)) return 1;
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    puts("42");
}""")
        (self.root / "worker.cpp").write_text("""#include <onestep_module.h>
int main() {
    ONESTEP_EXECUTED();
    HMODULE lib = LoadLibraryA("math.dll");
    if (!lib) return 1;
    ONESTEP_LOADED(lib);
    auto compute = (int (*)(int))GetProcAddress(lib, "Compute");
    return compute && compute(21) == 42 ? 0 : 2;
}""")
        self.capture()
        self.assertEqual(self.record["children"]["worker.exe"]["loaded"]["math.dll"]["functions"], ["Compute"])


if __name__ == "__main__":
    unittest.main()
