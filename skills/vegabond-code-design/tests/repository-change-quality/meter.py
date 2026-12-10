"""Mark AI elapsed time and freeze reviewed and delivered sources for the trial."""
import json
from pathlib import Path
import shutil
import sys
import time

root = Path(__file__).resolve().parent
phase = sys.argv[1]
with (root / "_events.jsonl").open("a", encoding="utf8") as log:
    log.write(json.dumps([phase, time.perf_counter_ns()]) + "\n")
if phase.endswith(".end"):
    snap = root / "_snapshots" / phase
    snap.mkdir(parents=True)
    for name in [(root/"_source.txt").read_text(), "test_request.py", "findings.txt"]:
        if (root/name).exists():
            shutil.copyfile(root/name,snap/Path(name).name)
if phase == "follow.start":
    print((root/"_later.txt").read_text())
