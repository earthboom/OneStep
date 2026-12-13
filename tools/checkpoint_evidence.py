"""Publish resumable, non-passing SQLite intents before releasing each processor."""
from contextlib import closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile

import check_evidence as evidence


def publish(path, data, *, replace=False):
    """Flush in the destination directory before exposing a complete file."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temp.unlink()
            raise
    try:
        if replace:
            os.replace(temp, path)
        elif os.name == "nt":
            os.rename(temp, path)  # Windows rejects an existing destination.
        else:
            os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)


@contextmanager
def exclusive(path):
    """A process-bound lock, not a PID file. An orphan child also checks its DB base under SQLite."""
    import msvcrt
    with path.with_suffix(".lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise ValueError("Verification or recovery is still active for this database") from exc
        yield


class Journal:
    def __init__(self, output, results, key, log=None):
        self.directory = output.with_name(output.name + ".checkpoints")
        self.log = log
        if log and (log.resolve() == output.resolve() or log.exists() or not log.parent.is_dir()):
            raise ValueError("Use a fresh checkpoint log separate from the output")
        self.results = results
        self.key = key
        self.sequence = 0

    def save(self, request, attempt):
        if not self.sequence:
            self.directory.mkdir()
        self.sequence += 1
        active = dict(base=request["base"], pid=attempt["pid"], step=self.sequence)
        if "remaining" in request:
            active["repair"] = attempt
        # Do not change the live row or let a checkpoint count as a completed check.
        row = dict(self.results[self.key], status="BLOCKED", reason="Processing in flight", checkpoint=active)
        raw = json.dumps({**self.results, self.key: row}, sort_keys=True).encode()
        path = self.directory / f"slot-{self.sequence % 2}.json"
        publish(path, raw, replace=self.sequence > 2)
        notice = json.dumps(dict(checkpoint=str(path.resolve()), sha256=hashlib.sha256(raw).hexdigest(),
                                 step=self.sequence, check=self.key))
        if self.log:
            with self.log.open("xb" if self.sequence == 1 else "ab") as stream:
                stream.write((notice + "\n").encode())
                stream.flush()
                os.fsync(stream.fileno())
        print(notice, file=sys.stderr, flush=True)


def settle(path):
    """Let SQLite recover a hot rollback journal and wait for any in-flight writer."""
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=3)) as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise ValueError("Unexpected business database journal mode")
            repaired = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='recovered'").fetchone()
            digest = evidence.file_digest(path)
            db.rollback()
            return digest, bool(repaired)
    except sqlite3.Error as exc:
        raise ValueError("Database busy or unavailable. Retry after the writer stops") from exc


def restore(root, row, trusted):
    """Accept zero or one outstanding transaction. Never infer a process exit code."""
    import processing_evidence as business
    import recover_evidence as recovery

    record = row["execution"]
    proof = record["processing"]
    active = row.pop("checkpoint")
    path = business.database(root, record)
    if (row["status"] != "BLOCKED" or path.name != proof.get("path")
            or evidence.document(root, path.name) != path or type(active.get("pid")) is not int
            or active["pid"] <= 0 or "recovery" in proof):
        raise ValueError("Invalid interrupted processing evidence")
    digest, repaired = settle(path)
    changed = digest != active["base"]
    history = proof.setdefault("interruptions", [])
    history.append(dict(checkpoint_sha256=trusted, step=active["step"], base=active["base"],
                        pid=active["pid"], phase="repair" if "repair" in active else "process",
                        committed=changed))
    if "repair" in active:
        intent = active["repair"]
        if (proof.get("failure_sha256") != active["base"] or intent["pid"] != active["pid"]
                or repaired != changed or "exit" in intent):
            raise ValueError("Mismatched interrupted repair")
        if not changed:
            return
        _, _, rows = business.readback(path, recovered=True)
        intent.update(interrupted=True, exit=None,
                      repairs=[dict(task=k, binding=b, changes=c) for k, b, _, _, c in rows])
        proof.update(recovery=intent, sha256=digest)
        business.verify(root, record)
        row.update(status="PASS")
        row.pop("reason")
        return

    attempts = proof["attempts"]
    if repaired or len(attempts) != active["step"] or not attempts:
        raise ValueError("Stale processing checkpoint")
    attempt = attempts[-1]
    if attempt["pid"] != active["pid"] or "exit" in attempt:
        raise ValueError("Invalid interrupted processor identity")
    state, ledger = business.readback(path)
    if len(ledger) != len(attempts) - 1 + int(changed):
        raise ValueError("Unexpected commit count since checkpoint")
    attempt.update(exit=None, interrupted=True, committed=changed, changes=ledger[-1][4] if changed else [])
    expected, _, _, _ = recovery.reconcile(root, record, ledger)
    if state != expected or evidence.file_digest(path) != digest:
        raise ValueError("Database differs from validated checkpoint progress")
    proof["failure_sha256"] = digest
