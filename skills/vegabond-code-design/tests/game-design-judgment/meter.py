"""Freeze the review before returning the producer's tie-break decision."""
import hashlib
import json
from pathlib import Path
import sys
import time

base=Path(__file__).resolve().parent
phase=sys.argv[1]
log=base/"clock.jsonl"
events=log.read_text(encoding="utf8").splitlines() if log.exists() else []
if ["start","handoff","end"][len(events)]!=phase:
    sys.exit("Out-of-sequence phase")
record=[phase,time.perf_counter_ns()]
if phase!="start":
    file=base/("review.txt" if phase=="handoff" else "revised.txt")
    record.append(hashlib.sha256(file.read_text(encoding="utf-8-sig").encode()).hexdigest())
with log.open("a",encoding="utf8") as out:
    out.write(json.dumps(record)+"\n")
if phase=="handoff":
    print((base/"memo.txt").read_text(encoding="utf8"))
