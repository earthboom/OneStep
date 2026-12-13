"""Independent queue coverage and external effect tests."""
import copy
import json
import os
import shutil
import sqlite3
import unittest

import task_evidence
import test_task_evidence as fixture
from work_evidence import WorkMismatch


def assignment(factor, value, key):
    return dict(exe="batch.exe", type=f"scale/{factor}", input=str(value),
                effects={"out:" + key: {"result": True}})


QUEUE = dict(first=assignment(3, 21, "first"), second=assignment(4, 22, "second"))
FILES = "observe_files.py"
CS_WRITE = r"""
        string dir = System.IO.Path.Combine("outbox", System.Environment.GetEnvironmentVariable("ONESTEP_TRACE"));
        System.IO.Directory.CreateDirectory(dir);
        string suffix = "." + System.Diagnostics.Process.GetCurrentProcess().Id + ".txt";
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "first" + suffix), type + "\n" + args[0] + "\n" + a);
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "second" + suffix), next + "\n" + input + "\n" + b);
"""
CPP_WRITE = r"""
    wchar_t dir[128], path[256];
    swprintf_s(dir, L"outbox\\%ls", _wgetenv(L"ONESTEP_TRACE"));
    CreateDirectoryW(L"outbox", NULL);
    CreateDirectoryW(dir, NULL);
    auto save = [&](const wchar_t *id, const wchar_t *kind, const wchar_t *value, const wchar_t *result) {
        swprintf_s(path, L"%ls\\%ls.%lu.txt", dir, id, GetCurrentProcessId());
        FILE *f = nullptr;
        if (_wfopen_s(&f, path, L"wt")) exit(3);
        fwprintf(f, L"%ls\n%ls\n%ls", kind, value, result);
        fclose(f);
    };
    save(L"first", type, argv[1], a);
    save(L"second", next, input, b);
"""


def program(case, native=False):
    code = fixture.NATIVE if native else fixture.BATCH
    write = CPP_WRITE if native else CS_WRITE
    if case in ("silent", "omitted", "all_silent"):
        code = "\n".join(line for line in code.splitlines()
                         if not (("ONESTEP_" in line or "OneStepEvidence." in line)
                                 and ('"second"' in line or case == "all_silent")))
    if case in ("omitted", "ghost"):
        write = "\n".join(line for line in write.splitlines() if '"second"' not in line)
    if case == "wrong":
        write = write.replace("input, b);", "input, a);").replace("+ b);", "+ a);")
    if case == "extra":
        write += next(line for line in write.splitlines() if '"second"' in line).replace('"second"', '"third"') + "\n"
    ok = 'puts("OK");' if native else 'System.Console.WriteLine("OK");'
    return code.replace(ok, write + "\n        " + ok)


@unittest.skipUnless(os.name == "nt" and fixture.CSC.is_file(), "Requires Windows Framework compiler")
class FileEffects(unittest.TestCase):
    def setUp(self):
        self.app = app = fixture.TaskEvidence()
        app.setUp()
        self.addCleanup(app.doCleanups)
        self.queue = app.root / "queue.json"
        self.queue.write_text(json.dumps(QUEUE))
        self.observer = app.root / FILES
        shutil.copyfile(fixture.TOOLS / FILES, self.observer)
        app.spec["tasks"]["observer"] = FILES
        app.spec["targets"].extend(["queue.json", FILES])
        app.source.write_text(program("silent"))

    def test_unreported_and_rerun(self):
        app = self.app
        prior = app.capture(observer=FILES)
        first, second = app.rows
        self.assertEqual(first["origin"], "probe+observer")
        self.assertEqual(second["origin"], "observer-only")
        self.assertIsNone(second["producer_pid"])
        self.assertEqual(second["expected"], "88")
        self.assertEqual(second["effects"], [dict(target="out:second", operation="create",
                                                  before=None, after="88")])
        old = app.record
        self.assertIn(b"--observer", app.capture(prior=prior, code=2))
        pin = app.capture(prior=prior, observer=FILES)
        self.assertNotEqual(old["trace_id"], app.record["trace_id"])
        app.record["observation"] = old["observation"]
        with self.assertRaises(ValueError):
            task_evidence.verify(app.spec, app.record)
        self.observer.write_text("raise SystemExit(9)")
        self.assertFalse(app.call("check", *pin, code=1)["complete"])

    def test_no_probe(self):
        self.app.source.write_text(program("all_silent"))
        self.app.capture(observer=FILES)
        self.assertEqual([r["origin"] for r in self.app.rows], ["observer-only"] * 2)

    @unittest.skipUnless(fixture.CL and os.environ.get("INCLUDE"), "Requires MSVC developer shell")
    def test_native(self):
        app = self.app
        (app.root / "batch.cpp").write_text(program("silent", True))
        app.spec.update(build=["cl.exe", "batch.cpp"], targets=["batch.cpp", *app.spec["targets"][1:]])
        app.build = ["--build", fixture.CL, "batch.cpp"]
        app.capture(observer=FILES)
        self.assertEqual(app.rows[1]["origin"], "observer-only")

    def test_child_writes_after_host_returns(self):
        app = self.app
        app.source.write_text("""class Batch {
    static void Main() {
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe", "21");
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
        System.Console.WriteLine("OK");
    }
}""")
        worker = program("all_silent").replace('System.Console.WriteLine("OK");', "")
        worker = worker.replace("class Batch", "class Worker").replace(
            "int n =", "OneStepEvidence.Executed(); System.Threading.Thread.Sleep(120); int n =")
        (app.root / "worker.cs").write_text(worker)
        self.queue.write_text(json.dumps({k: dict(v, exe="worker.exe") for k, v in QUEUE.items()}))
        app.spec["targets"].append("worker.cs")
        app.spec["children"] = {"worker.exe": dict(sources=["worker.cs"], entry="Worker.Main(System.String[])")}
        app.build.extend(["--child", "worker.exe", "worker.cs"])
        app.capture(observer=FILES)
        for row in app.rows:
            self.assertEqual(row["parent_pid"], app.record["image"]["pid"])
            self.assertIn(str(row["pid"]), app.record["children"])
            self.assertIsNone(row["argv"])

    def test_missing_even_with_sufficient_reported_tasks(self):
        self.queue.write_text(json.dumps(dict(QUEUE, third=assignment(5, 23, "third"))))
        self.app.source.write_text(program("both"))
        self.reject("third")

    def reject(self, reason, status="BLOCKED"):
        self.app.capture(code=1, observer=FILES)
        self.assertEqual(self.app.row["status"], status)
        self.assertIn(reason, self.app.row["reason"])
        self.assertFalse(self.app.rows)

    def test_report_without_write(self):
        self.app.source.write_text(program("ghost"))
        self.reject("Missing external commits")

    def test_unassigned_write(self):
        self.app.source.write_text(program("extra"))
        self.reject("outside the independent queue")

    def test_wrong_output(self):
        self.app.source.write_text(program("wrong"))
        self.reject("differs from external commit", "FAIL")

    def test_partial_probe_not_rescued(self):
        self.app.source.write_text(program("both").replace('OneStepEvidence.FinishTask("second", b.ToString());', ""))
        self.reject("missing start or completion")

    def test_observer_must_be_explicit(self):
        self.assertIn(b"--observer", self.app.capture(code=2))
        self.assertIn(b"--observer", self.app.capture(code=2, observer="different.py"))
        self.observer.write_text("print('{}')")
        self.assertIn(b"Invalid before observation", self.app.capture(code=2, observer=FILES))
        self.assertFalse((self.app.root / "outbox").exists())

    def database(self, action):
        app = self.app
        db = sqlite3.connect(app.root / "test.db")
        try:
            db.executescript("""
                CREATE TABLE output (name TEXT PRIMARY KEY, value TEXT);
                INSERT INTO output VALUES ('counter','12'), ('pending','21');
                CREATE TABLE ledger (trace TEXT, pid INT, input TEXT, result TEXT);
                CREATE TRIGGER apply AFTER INSERT ON ledger BEGIN
                    UPDATE output SET value=new.result WHERE name='counter';
                    DELETE FROM output WHERE name='pending';
                END;
            """)
        finally:
            db.close()
        self.queue.write_text(json.dumps({"first": dict(QUEUE["first"], effects={
            "counter": {"result": True}, "pending": None})}))
        app.spec["tasks"].update(min=1, required=["first"])
        app.source.write_text(r"""
using System;
using System.Runtime.InteropServices;
class Batch {
    [DllImport("winsqlite3.dll", ExactSpelling=true, CharSet=CharSet.Unicode)]
    static extern int sqlite3_open16(string file, out IntPtr db);
    [DllImport("winsqlite3.dll", ExactSpelling=true)]
    static extern int sqlite3_exec(IntPtr db, string sql, IntPtr a, IntPtr b, IntPtr c);
    [DllImport("winsqlite3.dll", ExactSpelling=true)]
    static extern int sqlite3_close(IntPtr db);
    static void Main(string[] args) {
        IntPtr db;
        if (sqlite3_open16("test.db", out db) != 0) throw new Exception();
        var trace = Guid.Parse(Environment.GetEnvironmentVariable("ONESTEP_TRACE")).ToString("N");
        var pid = System.Diagnostics.Process.GetCurrentProcess().Id;
        int input = int.Parse(args[0]);
        string sql = "BEGIN; INSERT INTO ledger VALUES ('" + trace + "'," + pid + "," +
                     input + "," + input * 3 + "); ACTION;";
        if (sqlite3_exec(db, sql, IntPtr.Zero, IntPtr.Zero, IntPtr.Zero) != 0) throw new Exception();
        sqlite3_close(db);
        Console.WriteLine("OK");
    }
}""".replace("ACTION", action))
        self.observer.write_text("""import json, sqlite3, sys
from pathlib import Path
req = json.load(sys.stdin)
root = Path(req.pop('root'))
db = sqlite3.connect((root/'test.db').as_uri()+'?mode=ro', uri=True)
db.execute('BEGIN')
req['tasks'] = json.loads((root/'queue.json').read_text())
req['state'] = dict(db.execute('SELECT name,value FROM output'))
req['commits'] = [dict(id='first', trace_id=t, pid=p, type='scale/3', input=i, result=r,
                       targets=['counter','pending'])
                  for t,p,i,r in db.execute('SELECT * FROM ledger WHERE trace=?', (req['trace_id'],))]
db.close()
print(json.dumps(req))""")

    def test_committed_transaction(self):
        self.database("COMMIT")
        self.app.capture(observer=FILES)
        self.assertEqual(self.app.rows[0]["effects"], [
            dict(target="counter", operation="update", before="12", after="63"),
            dict(target="pending", operation="delete", before="21", after=None)])

    def test_rollback(self):
        self.database("ROLLBACK")
        self.reject("Missing external commits")


class Reconciliation(unittest.TestCase):
    def setUp(self):
        self.spec = dict(tasks=dict(oracle="ref.py", observer=FILES), run=["batch.exe"])
        self.before = dict(phase="before", trace_id="run", tasks={}, commits=[], state={})
        self.commit = dict(id="second", pid=42, trace_id="run", type="scale/4", input="22",
                           result="88", targets=["out:second"])
        self.after = dict(phase="after", trace_id="run", tasks={"second": copy.deepcopy(QUEUE["second"])},
                          commits=[self.commit], state={"out:second": "88"})
        self.record = dict(id="uuid", image=dict(pid=42), children={}, trace_id="run",
                           inputs=dict(targets={FILES: "digest", "ref.py": "reference"}),
                           observation=dict(source=FILES, sha256="digest", before=self.before, after=self.after))

    def check(self):
        return task_evidence.correlate(self.spec, self.record)

    def test_new_independent_assignment_and_bound_audit(self):
        data = task_evidence.requests(self.check())
        self.record["task_oracle"] = dict(binding=task_evidence.binding(self.spec, self.record, data),
                                          exit=0, answers={"second": "88"})
        self.assertEqual(task_evidence.verify(self.spec, self.record)[0]["origin"], "observer-only")
        self.before["state"]["out:second"] = "87"
        with self.assertRaisesRegex(ValueError, "stale"):
            task_evidence.verify(self.spec, self.record)

    def test_noop_is_not_a_change(self):
        self.before["state"] = self.after["state"].copy()
        with self.assertRaisesRegex(ValueError, "no observable change"):
            self.check()

    def test_unassigned_change(self):
        self.before["state"]["unrelated"] = "keep"
        with self.assertRaisesRegex(WorkMismatch, "Unassigned"):
            self.check()

    def test_lost_or_rewritten_queue(self):
        for key in QUEUE:
            self.before["tasks"] = {key: QUEUE["first"]}
            with self.assertRaisesRegex(ValueError, "removed or redefined"):
                self.check()

    def test_wrong_state(self):
        self.after["state"]["out:second"] = "wrong"
        with self.assertRaisesRegex(WorkMismatch, "final state"):
            self.check()

    def test_stale_duplicate_or_misattributed_commit(self):
        for edit in [dict(trace_id="old"), dict(pid=43), dict(type="other"), dict(input="21"),
                     dict(targets=[]), dict(targets=["out:second"] * 2)]:
            self.after["commits"] = [dict(self.commit, **edit)]
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.check()
        self.after["commits"] = [self.commit] * 2
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check()

    def test_preexisting_commit(self):
        self.before["commits"].append(self.commit)
        with self.assertRaisesRegex(ValueError, "already present"):
            self.check()

    def test_ambiguous_target(self):
        self.after["tasks"]["first"] = self.after["tasks"]["second"]
        with self.assertRaisesRegex(ValueError, "shared"):
            self.check()

    def test_prior_observer_required(self):
        del self.record["observation"]
        with self.assertRaisesRegex(ValueError, "observer"):
            self.check()


if __name__ == "__main__":
    unittest.main()
