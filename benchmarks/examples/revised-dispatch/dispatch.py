"""Reduced dispatch example. Eligible loads are already in priority order."""
import json
from pathlib import Path
import sys

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
left = data["capacity"]
chosen = []
for scan, size in data["loads"]:
    if scan == 11 and not data["release_h"]:
        continue
    if size <= left:
        chosen.append(str(scan))
        left -= size
print(",".join(chosen) + "|" + str(left))
