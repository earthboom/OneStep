"""End-to-end checks from an authenticated delivery to a freshly reloaded account."""
import copy
import json
import os
import sqlite3
import unittest
from contextlib import closing

import processing_evidence
import test_pipe_receiver as fixture


HANDLER = """def apply(db, receipt):
    key = receipt["id"]
    amount = int(receipt["result"])
    db.execute("UPDATE state SET value = value + ? WHERE name = ?", (amount, "balance:" + key))
    db.execute("DELETE FROM state WHERE name = ?", ("pending:" + key,))
    db.execute("INSERT INTO state VALUES (?, ?)", ("posted:" + key, str(amount)))
    return True"""
CONTRACT = {
    "first": {"balance:first": {"before": "10", "after": "73"},
              "pending:first": {"before": "21", "after": None},
              "posted:first": {"before": None, "after": "63"}},
    "second": {"balance:second": {"before": "20", "after": "108"},
               "pending:second": {"before": "22", "after": None},
               "posted:second": {"before": None, "after": "88"}},
}


def handler(case):
    if case == "rollback":
        return HANDLER.replace("return True", "return False")
    if case == "crash":
        return HANDLER.replace("return True", "raise RuntimeError('after writes')")
    if case == "skip":
        return "def apply(db, receipt): return True"
    if case == "partial":
        return HANDLER.replace('    db.execute("DELETE', '    if key == "second": return True\n    db.execute("DELETE')
    if case == "wrong":
        return HANDLER.replace('int(receipt["result"])', 'int(receipt["result"]) + 1')
    if case == "repeat":
        return HANDLER.replace("return True", """db.execute("UPDATE state SET value=value WHERE name=?", ("balance:" + key,))
    return True""")
    if case == "lost":
        return HANDLER.replace("return True", "import atexit, os\n    atexit.register(os._exit, 7)\n    return True")
    return HANDLER


@unittest.skipUnless(os.name == "nt" and fixture.fixture.CSC.is_file(), "Requires Windows Framework compiler")
class Processing(unittest.TestCase):
    def setUp(self):
        sender = fixture.Sender()
        sender.setUp()
        self.addCleanup(sender.doCleanups)
        self.app = app = sender.app
        app.spec["targets"].extend(["settle.py", "effects.json"])
        app.spec["tasks"]["processing"] = dict(handler="settle.py", contract="effects.json")
        self.contract = app.root / "effects.json"
        self.contract.write_text(json.dumps(CONTRACT))
        self.source = app.root / "settle.py"
        self.source.write_text(HANDLER)

    def capture(self, case="normal", code=0, prior=None):
        self.source.write_text(handler(case))
        return self.app.capture(code=code, prior=prior, receiver="queue.json", handler="settle.py")

    def stored(self):
        path = self.app.root / self.app.record["processing"]["path"]
        return processing_evidence.readback(path)

    def test_settlement_and_reuse(self):
        pin = self.capture()
        first, second = self.app.rows
        self.assertEqual(second["origin"], "observer-only")
        self.assertEqual(second["processing"]["changes"][0],
                         dict(target="balance:second", before="20", after="108"))
        self.assertNotEqual(first["processing"]["binding"], second["processing"]["binding"])
        self.assertEqual(self.stored()[0], {"balance:first": "73", "posted:first": "63",
                                            "balance:second": "108", "posted:second": "88"})
        self.assertIn(b"--handler", self.app.capture(code=2, prior=pin, receiver="queue.json"))
        self.capture(prior=pin)
        self.assertNotEqual(first["processing"]["path"], self.app.rows[0]["processing"]["path"])
        self.assertEqual(self.stored()[0]["balance:first"], "73")

    def test_rollback(self):
        self.capture("rollback", 1)
        self.assertEqual(self.app.row["status"], "FAIL")
        self.assertEqual(self.stored()[1], [])
        self.assertEqual(self.stored()[0]["balance:first"], "10")

    def test_partial_durable_write(self):
        self.capture("partial", 1)
        self.assertIn("second: committed business changes", self.app.row["reason"])
        state, ledger = self.stored()
        self.assertEqual(len(ledger), 2)
        self.assertEqual(state["pending:second"], "22")
        self.assertNotIn("pending:first", state)
        self.assertFalse(self.app.rows)

    def test_lost_ack_after_commit(self):
        self.capture("lost", 1)
        attempt, = self.app.record["processing"]["attempts"]
        self.assertTrue(attempt["committed"])
        self.assertEqual(attempt["exit"], 7)
        self.assertEqual(self.stored()[0]["balance:first"], "73")
        self.assertFalse(self.app.rows)

    def test_changed_final_state(self):
        pin = self.capture()
        app = self.app
        path = app.root / app.record["processing"]["path"]
        with closing(sqlite3.connect(path)) as db:
            db.execute("UPDATE state SET value='74' WHERE name='balance:first'")
            db.commit()
        audit = app.call("check", *pin, "--show-work", code=1)
        self.assertFalse(audit["complete"])
        self.assertFalse(audit["work"])

    def test_crash_rolls_back(self):
        self.capture("crash", 1)
        self.assertIn("after writes", self.app.record["processing"]["attempts"][0]["stderr"])
        self.assertEqual(self.stored()[1], [])
        self.assertEqual(self.stored()[0]["pending:first"], "21")

    def test_success_without_effects(self):
        self.capture("skip", 1)
        self.assertEqual(self.app.record["processing"]["attempts"][0]["exit"], 0)
        self.assertIn("committed business changes", self.app.row["reason"])

    def test_same_final_value_extra_write(self):
        self.capture("repeat", 1)
        self.assertEqual(self.stored()[0]["balance:first"], "73")
        self.assertEqual(len(self.stored()[1][0][4]), 4)
        self.assertIn("committed business changes", self.app.row["reason"])

    def test_handler_cannot_commit_early(self):
        self.source.write_text(HANDLER.replace("return True", "db.commit()\n    return True"))
        self.app.capture(code=1, receiver="queue.json", handler="settle.py")
        self.assertIn("not authorized", self.app.record["processing"]["attempts"][0]["stderr"])
        self.assertEqual(self.stored()[1], [])
        self.assertEqual(self.app.row["status"], "FAIL")

    def test_receiver_rejection_gates_processing(self):
        self.app.source.write_text(fixture.program("duplicate"))
        self.capture(code=1)
        self.assertIn("rejected", self.app.row["reason"])
        self.assertNotIn("processing", self.app.record)
        self.assertFalse(list(self.app.root.glob("processed-*.sqlite3")))

    def test_oracle_rejection_gates_processing(self):
        self.app.reference.write_text("""print('{"first":"63","second":"42"}')""")
        self.capture(code=1)
        self.assertIn("independent expectation", self.app.row["reason"])
        self.assertNotIn("processing", self.app.record)

    def test_mixed_receipt_and_missing_database(self):
        pin = self.capture()
        app = self.app
        record = copy.deepcopy(app.record)
        record["processing"]["attempts"].reverse()
        with self.assertRaisesRegex(ValueError, "mixed business evidence"):
            processing_evidence.verify(app.root, record)
        (app.root / record["processing"]["path"]).rename(app.root / "missing.db")
        self.assertFalse(app.call("check", *pin, code=1)["complete"])

    def test_contract_review_before_launch(self):
        app = self.app
        self.assertIn(b"--handler", app.capture(code=2, receiver="queue.json"))
        self.assertIn(b"--handler", app.capture(code=2, receiver="queue.json", handler="other.py"))
        bad = copy.deepcopy(CONTRACT)
        bad["first"]["posted:second"] = bad["second"]["posted:second"]
        self.contract.write_text(json.dumps(bad))
        self.assertIn(b"shared", self.capture(code=2))
        self.contract.write_text(json.dumps({"first": CONTRACT["first"]}))
        self.assertIn(b"exactly", self.capture(code=2))
        del app.spec["tasks"]["receiver"]
        self.assertIn(b"requires a receiver", app.capture(code=2, handler="settle.py"))
        self.assertFalse(list(app.root.glob("received-*.jsonl")))

    def test_changed_handler_invalidates_audit(self):
        pin = self.capture()
        self.source.write_text("raise RuntimeError()")
        self.assertFalse(self.app.call("check", *pin, code=1)["complete"])

    def test_wrong_value_and_no_automatic_replay(self):
        self.capture("wrong", 1)
        self.assertIn("committed business changes", self.app.row["reason"])
        state, ledger = self.stored()
        self.assertEqual(state["balance:first"], "74")
        self.assertEqual(len(ledger), 1)
        self.assertEqual(state["balance:second"], "20")


if __name__ == "__main__":
    unittest.main()
