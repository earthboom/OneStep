"""Run one reviewed business handler. Its state changes and receipt share one transaction."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import runpy
import sqlite3
import sys


def authorize(action, table, column, database, trigger):
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION):
        return sqlite3.SQLITE_OK
    if action in (sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE):
        if database == "main" and table == "state":
            return sqlite3.SQLITE_OK
        if database == "temp" and table == "writes" and trigger in ("created", "updated", "removed"):
            return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def execute(db, callback, *args):
    # Restrict SQL writes to the business table. Reviewed Python still runs with user privileges.
    db.execute("DELETE FROM writes")
    db.set_authorizer(authorize)
    accepted = callback(db, *args)
    db.set_authorizer(lambda *args: sqlite3.SQLITE_OK)
    if accepted is not True or not db.in_transaction:
        raise ValueError("Business handler declined the transaction")
    return db.execute("SELECT name,prior,final FROM writes ORDER BY rowid").fetchall()


def repair(db, request, callbacks):
    if dict(db.execute("SELECT name,value FROM state")) != request["prior"]:
        raise ValueError("Recovery database changed before the write lock")
    db.execute("""CREATE TABLE recovered(task TEXT NOT NULL PRIMARY KEY, binding TEXT NOT NULL UNIQUE,
                  handler TEXT NOT NULL, pid INTEGER NOT NULL, changes TEXT NOT NULL)""")
    for item in request["remaining"]:
        receipt, expected = item["receipt"], item["expected"]
        key = receipt["id"]
        if item["action"] == "resume" or (item["action"] == "retry" and "resume" in callbacks):
            if "resume" not in callbacks:
                raise ValueError(f"Task {key}: partial commit requires resume(db, receipt, pending)")
            changes = execute(db, callbacks["resume"], receipt, tuple(sorted(expected)))
        else:
            changes = execute(db, callbacks["apply"], receipt)
        required = [(name, pair["before"], pair["after"]) for name, pair in expected.items()]
        if len(required) != len(changes) or any(change not in changes for change in required):
            raise ValueError(f"Task {key}: recovery must write each pending change exactly once")
        db.execute("INSERT INTO recovered VALUES (?,?,?,?,?)",
                   (key, item["binding"], request["handler_sha256"], os.getpid(), json.dumps(changes)))
    if dict(db.execute("SELECT name,value FROM state")) != request["final"]:
        raise ValueError("Recovery final state mismatch")


def main():
    request = json.load(sys.stdin)
    path = Path("handler.py")
    if hashlib.sha256(path.read_bytes()).hexdigest() != request["handler_sha256"]:
        raise ValueError("Handler changed before launch")
    callbacks = runpy.run_path(str(path))
    with closing(sqlite3.connect(Path(request["database"]).as_uri() + "?mode=rw", uri=True,
                                 isolation_level=None, cached_statements=0)) as db:
        db.executescript("""
            PRAGMA recursive_triggers=ON;
            CREATE TEMP TABLE writes (name, prior, final);
            CREATE TEMP TRIGGER created AFTER INSERT ON main.state BEGIN
                INSERT INTO writes VALUES (new.name,NULL,new.value);
            END;
            CREATE TEMP TRIGGER updated AFTER UPDATE ON main.state BEGIN
                SELECT CASE WHEN old.name != new.name THEN RAISE(ABORT,'Renamed state key') END;
                INSERT INTO writes VALUES (new.name,old.value,new.value);
            END;
            CREATE TEMP TRIGGER removed AFTER DELETE ON main.state BEGIN
                INSERT INTO writes VALUES (old.name,old.value,NULL);
            END;
            BEGIN IMMEDIATE;
        """)
        # An orphaned host must not write after another process has resumed this delivery.
        if (db.execute("PRAGMA journal_mode").fetchone()[0] != "delete"
                or hashlib.sha256(Path(request["database"]).read_bytes()).hexdigest() != request["base"]):
            raise ValueError("Business database changed before the write lock")
        if "remaining" in request:
            repair(db, request, callbacks)
        else:
            receipt = request["receipt"]
            key = receipt["id"]
            changes = execute(db, callbacks["apply"], receipt)
            db.execute("INSERT INTO applied VALUES (?,?,?,?,?)",
                       (key, request["binding"], request["handler_sha256"], os.getpid(), json.dumps(changes)))
        db.commit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
