"""Real verifier termination at controlled boundaries, never a process found by name."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
import unittest

import test_recover_evidence as recovery
import test_task_evidence as fixture


# Pause only this test's child verifier. Production code has no injected failure switches.
PAUSE = """
import importlib, sys, time
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
module = importlib.import_module(sys.argv.pop(1) + '_evidence')
point, marker = sys.argv.pop(1), Path(sys.argv.pop(1))
import checkpoint_evidence as journal
import processing_evidence as business

def pause():
    marker.touch()
    time.sleep(90)

save = journal.Journal.save
def saved(self, request, attempt):
    save(self, request, attempt)
    if point == 'dispatch':
        pause()
journal.Journal.save = saved

invoke = business.invoke
def invoked(*args):
    invoke(*args)
    if point == 'commit':
        pause()
business.invoke = invoked

publish = journal.publish
def publishing(path, data, **kwargs):
    if path == Path(sys.argv[sys.argv.index('--out')+1]):
        if point == 'result':
            pause()
        if point == 'storage':
            raise OSError('simulated result storage error')
    publish(path, data, **kwargs)
journal.publish = publishing
sys.exit(module.main())
"""


def interrupt(root, tools, tool, point, args, while_live=None):
    output = args[args.index("--out") + 1]
    marker = root / (output + ".ready")
    exe = getattr(sys, "_base_executable", None) or sys.executable
    command = [exe, "-I", "-B", "-c", PAUSE, str(tools), tool, point, str(marker), *args]
    env = dict(os.environ, TEMP=str(root), TMP=str(root), TMPDIR=str(root))
    if point == "orphan":
        env["TEST_DELAYED_HOST"] = str(marker)
    with subprocess.Popen(command, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        try:
            deadline = time.monotonic() + 75
            while not marker.exists() and child.poll() is None and time.monotonic() < deadline:
                time.sleep(0.01)
            if marker.exists() and while_live:
                while_live()
        finally:
            if child.poll() is None:
                child.kill()
            _, errors = child.communicate(timeout=15)
    if point == "storage":
        if child.returncode != 2 or b"simulated result storage error" not in errors:
            raise AssertionError(errors)
    elif not marker.exists() or not child.returncode:
        raise AssertionError(errors)
    markers = [json.loads(line) for line in errors.splitlines() if line.startswith(b'{"checkpoint"')]
    if not markers or (root / output).exists():
        raise AssertionError(errors)
    return [["--results", item["checkpoint"], "--trusted", item["sha256"]] for item in markers]


@unittest.skipUnless(os.name == "nt" and fixture.CSC.is_file(), "Requires Windows Framework compiler")
class Crash(unittest.TestCase):
    def setUp(self):
        case = recovery.Recovery()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.app = app = case.app
        (app.root / "spec.json").write_text(json.dumps(app.specs))
        self.args = ["spec.json", "batch", "--out", "first.json", *app.build, "--handler", "settle.py",
                     "--oracle", "reference.py", "--receiver", "queue.json", "--", *app.spec["run"]]

    def crash(self, point, case="normal", while_live=None):
        app = self.app
        (app.root / "settle.py").write_text(recovery.handler(case))
        self.pins = interrupt(app.root, fixture.TOOLS, "run", point, self.args, while_live)
        self.pin = self.pins[-1]
        row = json.loads(Path(self.pin[1]).read_bytes())["batch"]
        self.assertEqual(row["status"], "BLOCKED")
        self.run_id = row["execution"]["id"]
        self.path = app.root / row["execution"]["processing"]["path"]
        self.assertFalse(app.call("check", *self.pin, code=1)["complete"])

    def resume(self, pin=None, out="final.json", code=0):
        app = self.app
        result = app.call("recover", "batch", *(pin or self.pin), "--handler", "settle.py", "--out", out, code=code)
        if code:
            return result
        ref = ["--results", out, "--trusted", result["sha256"]]
        audit = app.call("check", *ref, "--show-work")
        self.assertTrue(audit["complete"])
        record = json.loads((app.root / out).read_bytes())["batch"]["execution"]
        self.assertEqual(record["id"], self.run_id)
        self.assertEqual(len(list(app.root.glob("received-*.jsonl"))), 1)
        self.proof = record["processing"]
        self.assertEqual(self.proof["path"], self.path.name)
        changes = [c["target"] for r in audit["work"]["batch"] for c in r["processing"]["changes"]]
        self.assertEqual((len(changes), len(set(changes))), (6, 6))
        self.assertEqual(recovery.business.processing_evidence.readback(self.path)[0],
                         {"balance:first":"73", "balance:second":"108", "posted:first":"63", "posted:second":"88"})
        return ref

    def test_restart_with_persisted_log_only(self):
        self.args[2:2] = ["--checkpoint-log", "trusted.jsonl"]
        self.crash("result")
        lines = (self.app.root / "trusted.jsonl").read_bytes().splitlines()
        self.assertEqual(len(lines), 2)
        notice = json.loads(lines[-1])
        pin = ["--results", notice["checkpoint"], "--trusted", notice["sha256"]]
        self.assertEqual(pin, self.pin)
        self.assertIn(b"recover_evidence", self.app.call(
            "run", "batch", *pin, "--out", "bad.json", "--reuse-build",
            "--handler", "settle.py", "--oracle", "reference.py", "--receiver", "queue.json",
            "--", *self.app.spec["run"], code=2))
        self.resume(pin)

    def test_stop_before_dispatch(self):
        self.crash("dispatch")
        self.resume()
        self.assertFalse(self.proof["interruptions"][0]["committed"])

    def test_stop_after_commit_and_repeat(self):
        self.crash("commit")
        pin = self.resume()
        self.assertIsNone(self.proof["attempts"][0]["exit"])
        self.assertEqual(self.proof["recovery"]["decisions"][0]["action"], "confirm")
        saved = self.path.read_bytes()
        self.assertEqual(self.resume(pin, "again.json")[-1], pin[-1])
        self.assertEqual(saved, self.path.read_bytes())

    def test_stop_before_publication(self):
        self.crash("result")
        saved = self.path.read_bytes()
        self.resume()
        self.assertNotIn("pid", self.proof["recovery"])
        self.assertEqual(saved, self.path.read_bytes())

    def test_output_error(self):
        self.crash("storage")
        self.resume()
        self.assertEqual(self.proof["recovery"]["repairs"], [])

    def test_stop_in_repair(self):
        self.crash("result", "partial")
        args = ["spec.json", "batch", *self.pin, "--out", "repair.json", "--handler", "settle.py"]
        pin = interrupt(self.app.root, fixture.TOOLS, "recover", "commit", args)[-1]
        saved = self.path.read_bytes()
        self.resume(pin)
        self.assertEqual(self.proof["recovery"]["decisions"][1]["pending"], ["pending:second", "posted:second"])
        self.assertIsNone(self.proof["recovery"]["exit"])
        self.assertEqual(saved, self.path.read_bytes())

    def test_stop_before_repair_dispatch(self):
        self.crash("commit")
        args = ["spec.json", "batch", *self.pin, "--out", "repair.json", "--handler", "settle.py"]
        pin = interrupt(self.app.root, fixture.TOOLS, "recover", "dispatch", args)[-1]
        self.resume(pin)
        self.assertEqual(len(self.proof["interruptions"]), 2)

    def test_stale_checkpoint(self):
        self.crash("result")
        self.assertIn(b"commit count", self.resume(self.pins[0], code=2))
        self.resume()

    def test_live_verifier(self):
        def check():
            path = self.app.root / "first.json.checkpoints" / "slot-1.json"
            pin = ["--results", str(path), "--trusted", hashlib.sha256(path.read_bytes()).hexdigest()]
            self.assertIn(b"still active", self.resume(pin, code=2))
        self.crash("dispatch", while_live=check)
        self.resume()

    def test_late_orphan_cannot_start_after_recovery(self):
        code = """import os, time, atexit
from pathlib import Path
flag = os.getenv("TEST_DELAYED_HOST")
if flag:
    marker = Path(flag)
    atexit.register(marker.with_suffix(".done").touch)
    marker.touch()
    deadline = time.monotonic() + 30
    while not marker.with_suffix(".go").exists() and time.monotonic() < deadline:
        time.sleep(0.01)
"""
        handler = recovery.handler("normal").replace(
            "def apply(db, receipt):", 'def apply(db, receipt):\n    if flag: marker.with_suffix(".called").touch()')
        app = self.app
        (app.root / "settle.py").write_text(code + handler)
        marker = app.root / "first.json.ready"
        self.pin = interrupt(app.root, fixture.TOOLS, "run", "orphan", self.args)[-1]
        record = json.loads(Path(self.pin[1]).read_bytes())["batch"]["execution"]
        self.run_id = record["id"]
        self.path = app.root / record["processing"]["path"]
        try:
            self.resume()
            saved = self.path.read_bytes()
        finally:
            marker.with_suffix(".go").touch()
            deadline = time.monotonic() + 10
            while not marker.with_suffix(".done").exists() and time.monotonic() < deadline:
                time.sleep(0.02)
        self.assertTrue(marker.with_suffix(".done").exists())
        self.assertFalse(marker.with_suffix(".called").exists())
        self.assertEqual(self.path.read_bytes(), saved)

    def test_mid_transaction_host_crash_and_verifier_stop(self):
        app = self.app
        code = recovery.handler("normal").replace(
            "    return True", '    import os\n    if key == "first": os._exit(23)\n    return True', 1)
        (app.root / "settle.py").write_text(code)
        self.pin = interrupt(app.root, fixture.TOOLS, "run", "commit", self.args)[-1]
        record = json.loads(Path(self.pin[1]).read_bytes())["batch"]["execution"]
        self.run_id = record["id"]
        self.path = app.root / record["processing"]["path"]
        self.resume()
        self.assertEqual(self.proof["recovery"]["decisions"][0]["action"], "retry")

    def test_changed_pin_and_state(self):
        self.crash("commit")
        self.assertIn(b"digest", self.resume([*self.pin[:-1], "0"*64], code=2))
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("UPDATE state SET value='74' WHERE name='balance:first'")
            db.commit()
        saved = self.path.read_bytes()
        self.assertIn(b"differs", self.resume(code=2))
        self.assertEqual(saved, self.path.read_bytes())


if __name__ == "__main__":
    unittest.main()
