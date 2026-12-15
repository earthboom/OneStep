"""Trace calls to a staged provider in a fresh interpreter for one dependency trial."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import threading


def main():
    # -I excludes the script directory. Load only the trusted sibling before project code.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from execution_trace import codes, seal
    sys.path.pop(0)
    request = json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
    receipt = Path(sys.argv[2])
    sys.argv = sys.argv[3:]
    sys.path.insert(0, str(Path(sys.argv[0]).parent))
    known = {}
    for name, expected in request["files"].items():
        path = Path(name).resolve(strict=True)
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Staged file changed")
        known[str(path)] = name, set(codes(compile(raw, str(path), "exec", dont_inherit=True)))
    chain = request["chain"]
    hits = {"matched": set(), "outside": set()}

    def owner(frame):
        code = frame.f_code
        entry = known.get(code.co_filename)
        if entry and code in entry[1]:
            return entry[0]
        return None

    def trace(frame, event, value):
        if event != "call" or owner(frame) != chain[0]:
            return None
        path = []
        while frame and len(path) < len(chain):
            name = owner(frame)
            if not name:
                break
            if not path or path[-1] != name:
                path.append(name)
            frame = frame.f_back
        lines = hits["matched" if path == chain else "outside"]

        def collect(current, kind, arg):
            if kind == "line":
                lines.add(current.f_lineno)
            return collect
        return collect

    threading.settrace(trace)
    sys.settrace(trace)
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        active = sys.gettrace() is trace and threading.gettrace() is trace
        sys.settrace(None)
        threading.settrace(None)
        if active:
            rows = {k: sorted(v) for k, v in hits.items()}
            with receipt.open("x", encoding="utf8") as stream:
                json.dump(dict(run=request["id"], hits=rows, seal=seal(request, rows)), stream)


if __name__ == "__main__":
    main()
