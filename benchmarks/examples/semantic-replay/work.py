import json
from pathlib import Path
import sqlite3
import sys


def dispatch(rows):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE job(id INTEGER PRIMARY KEY, route TEXT, owner INTEGER, state TEXT, "
                   "due INTEGER, score INTEGER, urgent INTEGER, hold INTEGER)")
        db.executemany("INSERT INTO job VALUES (?,?,?,?,?,?,?,?)", rows)
        db.execute("PRAGMA query_only=ON")
        return [row[0] for row in db.execute(Path("dispatch.sql").read_text(encoding="utf8"))]
    finally:
        db.close()


cases = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
print(json.dumps({"1.1": [dispatch(rows) for rows in cases["1.1"]]}, sort_keys=True))
