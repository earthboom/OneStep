"""Trusted Python bootstrap. Only the explicit runner invokes this file."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import threading
from types import CodeType


def seal(binding, hits):
    return hashlib.sha256(json.dumps([binding, hits], sort_keys=True).encode()).hexdigest()


def codes(code):
    yield code
    for value in code.co_consts:
        if isinstance(value, CodeType):
            yield from codes(value)


def scope(code):
    return f"{getattr(code, 'co_qualname', code.co_name)}@{code.co_firstlineno}"


def record_branch(current, owner, required, events, previous, offset):
    jumps = required.get("jumps", {})
    if previous in jumps:
        branch = jumps[previous]
        edge = "jump" if offset == branch["target"] else "next"
        events.add((owner, f"branch:{branch['line']}:{previous}:{edge}"))
        if "site" in branch:
            site = branch["site"]
            test = required["conditions"][site]
            result = branch["taken"] == (edge == "jump")
            word = str(result).lower()
            events.add((owner, f"decision:{site}:{word}"))
            name = test["variable"]
            actual = current.f_locals.get(name, current.f_globals.get(name))
            if (type(actual) is int and abs(actual - test["limit"]) <= 1
                    and test["outcomes"].get(str(actual)) is result):
                events.add((owner, f"boundary:{site}:{actual}:{word}"))


def observe(files, direct):
    # Restrict observations to matching code objects from the staged sources.
    # Merely compiling arbitrary text with a target's filename is insufficient.
    known, hits = {}, {}
    for name, data in files.items():
        path = Path(name).resolve(strict=True)
        source = path.read_bytes()
        if hashlib.sha256(source).hexdigest() != data["sha256"]:
            raise ValueError("Staged source changed before tracing")
        known[path] = (name, set(codes(compile(source, str(path), "exec", dont_inherit=True))))
        hits[name] = set()

    # On Python 3.14 enabling opcode tracing inside a call can miss its first
    # branch. Register direct branch events before executing any project code.
    watched = {}
    if direct:
        for path, (name, objects) in known.items():
            for code in objects:
                owner = scope(code)
                points = files[name]["points"].get(owner)
                if points and points.get("jumps"):
                    watched[str(path), code] = (owner, points, hits[name])

    def branch(code, offset, destination):
        point = watched.get((code.co_filename, code))
        if point:
            current = sys._getframe(1)
            if current.f_code is code:
                record_branch(current, *point, str(offset), destination)

    def trace(frame, event, arg):
        code = frame.f_code
        if event != "call" or code.co_filename.startswith("<"):
            return None
        item = known.get(Path(code.co_filename))
        if not item or code not in item[1]:
            return None
        name = item[0]
        owner = scope(code)
        required = files[name]["points"].get(owner)
        if not required:
            return None
        events = hits[name]
        if "call" in required:
            events.add((owner, "call"))
        jumps = required.get("jumps", {})
        frame.f_trace_opcodes = bool(jumps) and not direct
        previous = None

        def local(current, kind, value):
            nonlocal previous
            if kind == "line":
                line = current.f_lineno
                if line in required["lines"]:
                    events.add((owner, f"line:{line}"))
            elif kind == "opcode":
                offset = current.f_lasti
                record_branch(current, owner, required, events, previous, offset)
                previous = str(offset)
            return local
        return local
    return trace, hits, branch


def main():
    config = Path(sys.argv[1])
    receipt = Path(sys.argv[2])
    request = json.loads(config.read_text(encoding="utf8"))
    monitor = getattr(sys, "monitoring", None)
    direct = monitor is not None and hasattr(monitor.events, "BRANCH_LEFT")
    trace, hits, branch = observe(request["files"], direct)
    if direct:
        tool = next(i for i in (4, 3, 2, 1, 0, 5) if monitor.get_tool(i) is None)
        monitor.use_tool_id(tool, "onestep-branches")
        events = (monitor.events.BRANCH_LEFT, monitor.events.BRANCH_RIGHT)
        for event in events:
            monitor.register_callback(tool, event, branch)
        monitor.set_events(tool, events[0] | events[1])
    sys.argv = sys.argv[3:]
    sys.path.insert(0, str(Path(sys.argv[0]).parent))
    # Python 3.12 checks for an opcode-enabled frame when installing the hook.
    if not direct:
        sys._getframe().f_trace_opcodes = True
    threading.settrace(trace)
    sys.settrace(trace)
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
    finally:
        active = sys.gettrace() is trace
        sys.settrace(None)
        threading.settrace(None)
        if direct:
            active = active and monitor.get_events(tool) == (events[0] | events[1])
            monitor.set_events(tool, 0)
            for event in events:
                monitor.register_callback(tool, event, None)
            monitor.free_tool_id(tool)
        if active:
            report = dict(run_id=request["id"], binding=request["binding"],
                          hits={name: sorted(values) for name, values in hits.items()})
            report["binding"] = seal(request["binding"], report["hits"])
            with receipt.open("x", encoding="utf8") as stream:
                json.dump(report, stream, sort_keys=True)


if __name__ == "__main__":
    main()
