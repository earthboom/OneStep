"""Private, per-worktree experience journal. Only explicit commands persist data."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import time

from consolidate import related

ROOT = Path(__file__).resolve().parents[3]
KINDS = {"failure", "method", "decision", "preference", "correction"}
OUTCOMES = {"retrieved", "applicable", "verified", "rejected", "failed", "invalidated"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}")
SECRET = re.compile(r"(?i)-----BEGIN .*PRIVATE KEY|(?:password|api[_-]?key|token|secret)\s*[:=]\s*\S+|"
                    r"\bBearer\s+\S+|\b(?:sk-|ghp_|github_pat_)\S{12,}")
FIELDS = {"id", "kind", "scope", "trigger", "action", "except", "check", "evidence"}


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def identity(project):
    return digest(os.path.normcase(str(project)))[:32]


def private_root():
    return Path(os.environ.get("ONESTEP_HOME") or Path.home() / ".onestep").expanduser().absolute()


def ordinary(path):
    if path.is_symlink() or (path.exists() and getattr(path.lstat(), "st_file_attributes", 0)
                             & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError(f"Linked path refused: {path}")


def document(project, name):
    if (not isinstance(name, str) or not name or "\\" in name or ":" in name
            or not name.lower().endswith(".md") or name.lower().endswith(".kr.md")
            or any(s in ("", ".", "..") or s.startswith(".") or s.rstrip(" .") != s
                   for s in name.split("/"))):
        raise ValueError("Expected a project-relative canonical Markdown file")
    path = project
    for part in name.split("/"):
        path /= part
        ordinary(path)
    if not path.resolve(strict=True).is_relative_to(project) or not path.is_file():
        raise ValueError("Source outside project or missing")
    return path


def text(value, limit=600):
    if (not isinstance(value, str) or not value.strip() or len(value) > limit
            or SECRET.search(value) or any(ord(c) < 32 for c in value)):
        raise ValueError("Use short single-line, non-sensitive fields")
    return value.strip()


def validate(note):
    if not isinstance(note, dict) or not FIELDS <= note.keys() <= FIELDS | {"aliases", "failed"}:
        raise ValueError("Required: " + ", ".join(sorted(FIELDS)) + ". Optional: aliases, failed")
    result = {field: text(note[field]) for field in FIELDS}
    if not ID.fullmatch(result["id"]) or result["kind"] not in KINDS:
        raise ValueError("Invalid stable ID or kind")
    if "failed" in note:
        result["failed"] = text(note["failed"])
    aliases = note.get("aliases", [])
    if not isinstance(aliases, list) or len(aliases) > 8:
        raise ValueError("Expected up to eight short aliases")
    result["aliases"] = [text(alias, 120) for alias in aliases]
    return result


class Journal:
    """No creation on reads. A failed transaction leaves its pending turn intact."""
    def __init__(self, project, write=False):
        self.project = Path(project).resolve(strict=True)
        if not self.project.is_dir():
            raise ValueError("Project must be a directory")
        base = private_root()
        self.path = base / "experience" / identity(self.project) / "journal.sqlite3"
        if self.path.is_relative_to(self.project):
            raise ValueError("Keep ONESTEP_HOME outside the working project")
        for path in [base, base / "experience", self.path.parent, self.path]:
            ordinary(path)
        for suffix in ("-journal", "-wal", "-shm"):
            ordinary(self.path.with_name(self.path.name + suffix))
        self.db = None
        if not write and not self.path.exists():
            return
        if write:
            self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        uri = self.path.as_uri() + ("?mode=rwc" if write else "?mode=ro")
        self.db = sqlite3.connect(uri, uri=True, timeout=4)
        self.db.execute("PRAGMA trusted_schema=OFF")
        if write:
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS config (name TEXT PRIMARY KEY, data TEXT);
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT COLLATE NOCASE, revision INTEGER, data TEXT, stamp INTEGER,
                    PRIMARY KEY(id, revision));
                CREATE TABLE IF NOT EXISTS outcomes (
                    ref TEXT, version TEXT, turn TEXT, outcome TEXT, evidence TEXT, stamp INTEGER,
                    PRIMARY KEY(ref, version, turn, outcome));
                CREATE TABLE IF NOT EXISTS turns (turn TEXT PRIMARY KEY, state TEXT, stamp INTEGER);
            """)
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("INSERT OR IGNORE INTO config VALUES ('root', ?)", (str(self.project),))
        owner = self.db.execute("SELECT data FROM config WHERE name='root'").fetchone()
        if not owner or Path(owner[0]) != self.project:
            self.db.close()
            raise ValueError("Journal belongs to a different worktree")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self.db:
            try:
                self.db.__exit__(*exc)
            finally:
                self.db.close()

    def profile(self):
        row = self.db and self.db.execute("SELECT data FROM config WHERE name='profile'").fetchone()
        return json.loads(row[0]) if row else {"sources": [], "shared": []}

    def configured(self):
        return bool(self.db and self.db.execute("SELECT 1 FROM config WHERE name='profile'").fetchone())

    def configure(self, sources, shared):
        if len(sources) > 40 or len(shared) > 20:
            raise ValueError("Select specific source files and domains")
        for name in sources:
            document(self.project, name)
        # Only this checkout's authorized domains, optionally restricted by scope.
        for item in shared:
            pair, _, scope = text(item, 140).partition(":")
            store, _, domain = pair.partition("/")
            if (store not in ("knowledge", "records") or not ID.fullmatch(domain)
                    or not (ROOT / store / domain).is_dir() or (":" in item and not scope.strip())):
                raise ValueError(f"Unknown shared domain: {domain}")
        data = dict(sources=sorted(set(sources)), shared=sorted(set(shared)))
        self.db.execute("INSERT OR REPLACE INTO config VALUES ('profile', ?)", (json.dumps(data),))
        return data

    def notes(self):
        if not self.db:
            return []
        rows = self.db.execute("""SELECT n.revision, n.data FROM notes n JOIN
                (SELECT id, MAX(revision) AS rev FROM notes GROUP BY id) v
                ON n.id=v.id AND n.revision=v.rev ORDER BY n.stamp DESC""")
        return [dict(json.loads(data), revision=rev) for rev, data in rows]

    def pending(self):
        if not self.db:
            return []
        return [row[0] for row in self.db.execute(
            "SELECT turn FROM turns WHERE state='pending' ORDER BY stamp DESC")]

    def mark(self, turn, state):
        if not turn:
            return
        if not ID.fullmatch(turn):
            raise ValueError("Invalid turn")
        if state == "pending":
            self.db.execute("INSERT OR IGNORE INTO turns VALUES (?,?,?)", (turn, state, int(time.time())))
        else:
            self.db.execute("INSERT OR REPLACE INTO turns VALUES (?,?,?)", (turn, state, int(time.time())))
        self.db.execute("DELETE FROM turns WHERE state!='pending' AND stamp<?", (int(time.time())-604800,))

    def save(self, data, expected=None, distinct=False, turn=None):
        note = validate(data)
        entries = self.notes()
        old = next((n for n in entries if n["id"].lower() == note["id"].lower()), None)
        if old and dict(note, revision=old["revision"]) == old:
            self.mark(turn, "saved")
            return dict(id=old["id"], revision=old["revision"], changed=False)
        revision = old["revision"] if old else 0
        if old and old["id"] != note["id"]:
            raise ValueError("Retain the exact spelling of the original ID")
        if (expected or 0) != revision:
            raise ValueError(f"Inspect current note first. Revision is {revision}")
        nearby = related(note, entries)
        if not old and nearby and not distinct:
            raise ValueError(f"Inspect related notes {nearby}. Use --distinct only for a separate case")
        self.db.execute("INSERT INTO notes VALUES (?,?,?,?)",
                        (note["id"], revision+1, json.dumps(note), int(time.time())))
        self.mark(turn, "saved")
        return dict(id=note["id"], revision=revision+1, changed=True, related=nearby)

    def outcome(self, ref, version, turn, outcome, evidence):
        if not turn or not ID.fullmatch(turn) or outcome not in OUTCOMES:
            raise ValueError("Supply turn and valid outcome")
        if not re.fullmatch(r"(?:private|project|shared|native):[a-zA-Z0-9._-]+", ref):
            raise ValueError("Use the result ref and version")
        if not re.fullmatch("[0-9a-f]{64}", version):
            raise ValueError("Use the result version")
        if ref.startswith("private:") and not any("private:"+n["id"] == ref and digest(n) == version
                                                 for n in self.notes()):
            raise ValueError("Unknown or outdated private note")
        self.db.execute("INSERT OR IGNORE INTO outcomes VALUES (?,?,?,?,?,?)",
                        (ref, version, turn, outcome, text(evidence), int(time.time())))

    def warnings(self):
        if not self.db:
            return {}
        return {(r, v): state for r, v, state in self.db.execute(
            "SELECT ref,version,outcome FROM outcomes WHERE outcome IN ('failed','invalidated') "
            "ORDER BY outcome='invalidated'")}

    def status(self):
        history = self.db.execute("SELECT outcome, COUNT(*) FROM outcomes GROUP BY outcome") if self.db else []
        return dict(configured=self.configured(), profile=self.profile(), notes=len(self.notes()), pending=self.pending(),
                    outcomes=dict(history))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["configure", "save", "review", "skip", "status", "show"])
    parser.add_argument("--project", required=True)
    parser.add_argument("--source", action="append", default=[])
    parser.add_argument("--shared", action="append", default=[])
    parser.add_argument("--turn")
    parser.add_argument("--expected", type=int)
    parser.add_argument("--distinct", action="store_true")
    parser.add_argument("--ref")
    parser.add_argument("--version")
    parser.add_argument("--revision", type=int, help="Read a previous private revision with show")
    parser.add_argument("--outcome", choices=sorted(OUTCOMES))
    parser.add_argument("--evidence")
    args = parser.parse_args()
    cmd = args.command
    with Journal(args.project, cmd not in ("show", "status")) as journal:
        if cmd == "configure":
            result = journal.configure(args.source, args.shared)
        elif cmd == "save":
            payload = sys.stdin.buffer.read(32769)
            if len(payload) > 32768:
                raise ValueError("Expected one short lesson")
            result = journal.save(json.loads(payload.decode("utf-8-sig")), args.expected,
                                  args.distinct, args.turn)
        elif cmd == "review":
            journal.outcome(args.ref or "", args.version or "", args.turn, args.outcome, args.evidence)
            result = {"reviewed": args.ref}
        elif cmd == "skip":
            if not args.turn:
                parser.error("skip requires --turn")
            journal.mark(args.turn, "skipped")
            result = {"skipped": args.turn}
        elif cmd == "show":
            if args.revision and journal.db and (args.ref or "").startswith("private:"):
                row = journal.db.execute("SELECT data FROM notes WHERE id=? AND revision=?",
                                         (args.ref[8:], args.revision)).fetchone()
                result = dict(json.loads(row[0]), revision=args.revision) if row else None
            else:
                result = next((n for n in journal.notes() if "private:"+n["id"] == args.ref), None)
            if not result:
                raise ValueError("Private note not found")
        else:
            result = journal.status()
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        sys.exit(str(error))
