"""Recover the original receiver run without replaying its completed effects."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import os
import sqlite3
import subprocess
import sys
import unittest

import test_processing_evidence as business
import test_task_evidence as fixture


RESUME = """def resume(db, receipt, pending):
    key = receipt["id"]
    amount = int(receipt["result"])
    if "balance:" + key in pending:
        db.execute("UPDATE state SET value=value+? WHERE name=?", (amount, "balance:" + key))
    if "pending:" + key in pending:
        db.execute("DELETE FROM state WHERE name=?", ("pending:" + key,))
    if "posted:" + key in pending:
        db.execute("INSERT INTO state VALUES (?,?)", ("posted:" + key, str(amount)))
    return True"""


def handler(case):
    if case == "last_lost":
        return handler("lost").replace('key == "first"', 'key == "second"')
    if case == "twice":
        return business.handler("rollback") + "\n\n" + RESUME
    body = business.handler(case)
    if case in ("rollback", "lost"):
        body = body.replace("    return False", '    return key != "first"').replace(
            "    atexit.register", '    if key == "first": atexit.register')
    if case == "unsafe":
        return business.handler("partial") + "\n\n" + RESUME.replace('if "balance:" + key in pending:', "if True:")
    if case == "no_resume":
        return business.handler("partial")
    return body + "\n\n" + RESUME


@unittest.skipUnless(os.name == "nt" and fixture.CSC.is_file(), "Requires Windows Framework compiler")
class Recovery(unittest.TestCase):
    def setUp(self):
        case = business.Processing()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.app = case.app

    def fail_run(self, case):
        app = self.app
        (app.root / "settle.py").write_text(handler(case))
        self.pin = app.capture(code=1, receiver="queue.json", handler="settle.py")
        self.path = app.root / app.record["processing"]["path"]
        self.before = self.path.read_bytes()
        self.original = app.record["processing"]["attempts"]

    def recover(self, code=0, prior=None, out="repaired.json"):
        args = [*(prior or self.pin), "--handler", "settle.py", "--out", out]
        result = self.app.call("recover", "batch", *args, code=code)
        if code == 2:
            return result
        self.repaired = json.loads((self.app.root / out).read_bytes())["batch"]
        ref = ["--results", out, "--trusted", result["sha256"]]
        audit = self.app.call("check", *ref, "--show-work", code=code)
        self.assertEqual(audit["complete"], code == 0)
        self.rows = audit["work"].get("batch", [])
        if not code:
            record = self.repaired["execution"]
            self.assertEqual(record["id"], self.app.record["id"])
            self.assertEqual(record["processing"]["attempts"], self.original)
            self.assertEqual(record["observation"], self.app.record["observation"])
            self.assertEqual(len(list(self.app.root.glob("received-*.jsonl"))), 1)
            state, _ = business.processing_evidence.readback(self.path)
            self.assertEqual(state, {"balance:first": "73", "posted:first": "63",
                                     "balance:second": "108", "posted:second": "88"})
        return ref

    def actions(self):
        return [r["processing"]["recovery"]["action"] for r in self.rows]

    def test_resumes_only_missing_effects(self):
        self.fail_run("partial")
        repaired = self.recover()
        self.assertEqual(self.actions(), ["skip", "resume"])
        repairs = self.repaired["execution"]["processing"]["recovery"]["repairs"]
        self.assertEqual([c[0] for c in repairs[0]["changes"]], ["pending:second", "posted:second"])
        self.assertEqual(len(repairs), 1)
        after = self.path.read_bytes()
        self.assertIn(b"stale", self.recover(2, out="stale.json"))
        repeat = self.recover(prior=repaired, out="repeat.json")
        self.assertEqual(repeat[-1], repaired[-1])
        self.assertEqual(after, self.path.read_bytes())

    def test_retry_rollback_then_start_pending(self):
        self.fail_run("rollback")
        self.recover()
        self.assertEqual(self.actions(), ["retry", "start"])

    def test_lost_ack_not_replayed(self):
        self.fail_run("lost")
        self.recover()
        self.assertEqual(self.actions(), ["confirm", "start"])
        self.assertEqual([r[0] for r in business.processing_evidence.readback(
            self.path, recovered=True)[2]], ["second"])

    def test_repeated_write_rolls_back(self):
        self.fail_run("unsafe")
        self.recover(1)
        self.assertFalse(self.rows)
        self.assertEqual(self.path.read_bytes(), self.before)

    def test_missing_resume_does_not_reapply(self):
        self.fail_run("no_resume")
        self.recover(1)
        self.assertEqual(self.path.read_bytes(), self.before)

    def test_acknowledgement_only_no_writes(self):
        self.fail_run("last_lost")
        self.recover()
        self.assertEqual(self.actions(), ["skip", "confirm"])
        self.assertEqual(self.path.read_bytes(), self.before)
        self.assertNotIn("pid", self.repaired["execution"]["processing"]["recovery"])

    def test_concurrent_recovery(self):
        self.fail_run("partial")

        def request(n):
            return subprocess.run([sys.executable, "-B", fixture.TOOLS / "recover_evidence.py",
                                   "spec.json", "batch", *self.pin, "--handler", "settle.py",
                                   "--out", f"parallel{n}.json"], cwd=self.app.root,
                                  capture_output=True, timeout=60)

        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(request, range(2)))
        self.assertEqual(sorted(r.returncode for r in responses), [0, 2], responses)
        winner = next(i for i, r in enumerate(responses) if r.returncode == 0)
        digest = json.loads(responses[winner].stdout)["sha256"]
        self.assertTrue(self.app.call("check", "--results", f"parallel{winner}.json",
                                      "--trusted", digest)["complete"])
        state, _, repairs = business.processing_evidence.readback(self.path, recovered=True)
        self.assertEqual(state["balance:second"], "108")
        self.assertEqual(len(repairs), 1)

    def test_failed_second_step_reverts_whole_recovery(self):
        self.fail_run("twice")
        pin = self.recover(1)
        self.assertEqual(self.before, self.path.read_bytes())
        self.recover(1, prior=pin, out="retry.json")
        self.assertEqual(self.before, self.path.read_bytes())
        history = self.repaired["execution"]["processing"]["failed_recoveries"]
        self.assertEqual(len(history), 2)
        self.assertTrue(all("declined" in attempt["stderr"] for attempt in history))

    def test_conflicting_committed_value_not_repaired(self):
        self.fail_run("wrong")
        self.assertIn(b"conflicting or duplicate", self.recover(2))
        self.assertEqual(self.path.read_bytes(), self.before)

    def test_duplicate_original_write_not_repaired(self):
        self.fail_run("repeat")
        self.assertIn(b"conflicting or duplicate", self.recover(2))
        self.assertEqual(self.path.read_bytes(), self.before)

    def test_changed_db_before_recovery(self):
        self.fail_run("partial")
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("UPDATE state SET value='200' WHERE name='balance:second'")
            db.commit()
        changed = self.path.read_bytes()
        self.assertIn(b"stale", self.recover(2))
        self.assertEqual(self.path.read_bytes(), changed)

    def test_stale_handler_or_pin(self):
        self.fail_run("partial")
        self.assertIn(b"digest", self.recover(2, prior=[*self.pin[:-1], "0"*64]))
        (self.app.root / "settle.py").write_text("raise RuntimeError()")
        self.assertIn(b"stale execution inputs", self.recover(2))
        self.assertEqual(self.before, self.path.read_bytes())

    def test_changed_delivery(self):
        self.fail_run("partial")
        delivery = self.app.record["observation"]["receiver"]["path"]
        (self.app.root / delivery).write_text("altered")
        self.assertIn(b"receiver output", self.recover(2))
        self.assertEqual(self.before, self.path.read_bytes())

    def test_dependent_gate_and_reaudit(self):
        self.fail_run("partial")
        repaired = self.recover()
        app = self.app
        app.specs["final"] = dict(source="dependent", check="later", expected="OK",
                                  targets=["batch.cs"], proof="later.txt", depends_on=["batch"])
        (app.root / "spec.json").write_text(json.dumps(app.specs))
        self.assertFalse(app.call("check", *self.pin, "--before", "final", code=1)["ready"])
        self.assertTrue(app.call("check", *repaired, "--before", "final")["ready"])
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("DELETE FROM recovered")
            db.commit()
        self.assertFalse(app.call("check", *repaired, "--before", "final", code=1)["ready"])


if __name__ == "__main__":
    unittest.main()
