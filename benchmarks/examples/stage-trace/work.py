import json
from pathlib import Path
import sys


def age(day):
    return day >= 30


def active(state):
    return state == "active"


cases = json.loads(Path(sys.argv[1]).read_text())
print(json.dumps({"1.1": [age(day) for day in cases["1.1"]],
                  "1.2": [active(state) for state in cases["1.2"]]}, sort_keys=True))
