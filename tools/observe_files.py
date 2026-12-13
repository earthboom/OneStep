"""Example read-only observer for an independent queue and per-run output files."""
import json
from pathlib import Path
import re
import stat
import sys


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate queue key")
    return data


def plain(path, directory=False):
    info = path.lstat()
    if (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not (stat.S_ISDIR if directory else stat.S_ISREG)(info.st_mode)):
        raise ValueError("Expected a plain directory or file")
    return path


def observe(request):
    root = Path(request["root"])
    trace = request["trace_id"]
    if not re.fullmatch("[0-9a-f]{32}", trace):
        raise ValueError("Invalid trace")
    queue = plain(root / "queue.json").read_text(encoding="utf-8-sig")
    plan = json.loads(queue, object_pairs_hook=unique)
    for key, job in plan.items():
        if (not re.fullmatch("[A-Za-z0-9_-]+", key)
                or job["effects"] != {"out:" + key: {"result": True}}):
            raise ValueError("Expected one output per task")
    state, commits = {}, []
    data = dict(trace_id=trace, phase=request["phase"], tasks=plan, state=state, commits=commits)
    try:
        folder = plain(plain(root / "outbox", True) / trace, True)
    except FileNotFoundError:
        return data
    if request["phase"] == "before":
        raise ValueError("Output directory already exists")
    for path in sorted(folder.iterdir()):
        match = re.fullmatch(r"([A-Za-z0-9_-]+)\.([1-9][0-9]*)\.txt", path.name)
        if not match:
            raise ValueError("Unexpected output file")
        key, pid = match.groups()
        kind, value, result = plain(path).read_text(encoding="utf-8-sig").splitlines()
        target = "out:" + key
        state[target] = result
        commits.append(dict(id=key, pid=int(pid), trace_id=trace, type=kind, input=value,
                            result=result, targets=[target]))
    return data


if __name__ == "__main__":
    print(json.dumps(observe(json.load(sys.stdin))))
