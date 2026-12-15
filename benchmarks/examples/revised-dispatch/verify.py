"""Independent small-input oracle. Prefer the earliest feasible inclusion at each position."""
from itertools import product
import json
from pathlib import Path
import sys

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
eligible = [(key, size) for key, size in data["loads"] if data["release_h"] or key != 11]
for mask in product((True, False), repeat=len(eligible)):
    selected = [row for take, row in zip(mask, eligible) if take]
    used = sum(size for _, size in selected)
    if used <= data["capacity"]:
        print(",".join(str(key) for key, _ in selected) + "|" + str(data["capacity"] - used))
        break
