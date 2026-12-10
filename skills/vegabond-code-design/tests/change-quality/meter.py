"""Record phase boundaries on the host monotonic clock and freeze delivered files."""
import json
from pathlib import Path
import shutil
import sys
import time

root = Path(__file__).resolve().parent
event = sys.argv[1]
with (root / "events.jsonl").open("a", encoding="utf-8") as log:
    log.write(json.dumps({"event": event, "ns": time.perf_counter_ns()}) + "\n")
if event.endswith(".end"):
    target = root / "snapshots" / event
    shutil.copytree(root / "app", target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
