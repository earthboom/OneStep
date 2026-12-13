"""Verify per-parent runtime dispatches against per-process arguments and results."""
from collections import defaultdict


class WorkMismatch(ValueError):
    """The worker reported a concrete value that contradicts its contract."""


def string(value):
    return isinstance(value, str) and "\0" not in value


def validate(work, name):
    if not isinstance(work, dict) or set(work) - {"cases", "min", "max", "required"}:
        raise ValueError(f"{name} needs a work contract")
    cases = work.get("cases")
    if not isinstance(cases, dict) or not cases:
        raise ValueError(f"{name} needs nonempty work cases")
    for key, case in cases.items():
        if (not string(key) or not key.strip() or not isinstance(case, dict)
                or set(case) != {"args", "expected"} or not string(case["expected"])
                or not isinstance(case["args"], list) or not all(map(string, case["args"]))):
            raise ValueError(f"{name} needs argument arrays and text results for every case")
    low, high = bounds(work)
    required = work.get("required", [])
    if (type(low) is not int or type(high) is not int or not 0 <= low <= high <= len(cases)
            or not isinstance(required, list) or not all(string(k) and k in cases for k in required)
            or len(set(required)) != len(required) or len(required) > high):
        raise ValueError(f"Invalid work bounds or required IDs for {name}")


def bounds(work):
    size = len(work["cases"])
    return work.get("min", size), work.get("max", size)


class WorkAudit:
    """Consume each dispatch and result exactly once, independent of completion order."""

    def __init__(self, record):
        self.dispatches = defaultdict(dict)
        self.starts = {}
        self.results = {}
        events = record.get("work_events", [])
        if not isinstance(events, list):
            raise ValueError("Invalid work events")
        for index, event in enumerate(events):
            if (not isinstance(event, dict) or type(event.get("pid")) is not int or event["pid"] <= 0
                    or event.get("trace_id") != record["trace_id"]):
                raise ValueError("Unbound work event")
            pid = event["pid"]
            if event.get("kind") == "dispatch":
                exe, key = event.get("exe"), event.get("id")
                if not string(exe) or not string(key) or not key:
                    raise ValueError("Invalid dispatch")
                group = self.dispatches[pid, exe]
                if key in group:
                    raise ValueError(f"Parent PID {pid}: duplicate dispatch for {exe} / {key}")
                group[key] = index
            elif event.get("kind") == "begin":
                argv = event.get("argv")
                if pid in self.starts or not isinstance(argv, list) or not argv or not all(map(string, argv)):
                    raise ValueError(f"PID {pid}: invalid or duplicate work arguments")
                self.starts[pid] = index, argv
            elif event.get("kind") == "result":
                if pid in self.results or not string(event.get("value")):
                    raise ValueError(f"PID {pid}: invalid or duplicate result")
                self.results[pid] = index, event
            else:
                raise ValueError("Unknown work event")

    def check(self, parent, name, work, items):
        planned = self.dispatches.pop((parent, name), {})
        low, high = bounds(work)
        context = f"Parent PID {parent}, {name}"
        if not low <= len(planned) <= high or not set(work.get("required", [])) <= planned.keys():
            raise ValueError(f"{context}: work coverage outside contract")
        if planned.keys() - work["cases"].keys():
            raise ValueError(f"{context}: undeclared task ID")
        if len(items) != len(planned):
            raise ValueError(f"{context}: dispatched {len(planned)}, observed {len(items)}")
        matches = []
        for item in items:
            pid = item["image"]["pid"]
            if pid not in self.starts:
                raise ValueError(f"PID {pid}: missing work arguments")
            if pid not in self.results:
                raise ValueError(f"PID {pid}: missing work result")
            begin, argv = self.starts.pop(pid)
            index, result = self.results.pop(pid)
            key, *args = argv
            if key not in planned:
                raise ValueError(f"PID {pid}: unexpected or repeated task ID {key!r}")
            first = item.get("first_event")
            if type(first) is not int or not planned.pop(key) < first <= begin < index:
                raise ValueError(f"PID {pid}: task {key} was not dispatched before observation")
            matches.append((key, pid, args, result["value"]))
        # Diagnose missing/duplicate IDs before comparing values, regardless of PID order.
        for key, pid, args, value in sorted(matches):
            case = work["cases"][key]
            if args != case["args"]:
                raise WorkMismatch(f"PID {pid}: task {key} argument mismatch")
            if value != case["expected"]:
                raise WorkMismatch(f"PID {pid}: task {key} result mismatch")

    def finish(self):
        if self.dispatches or self.starts or self.results:
            raise ValueError("Unexpected work evidence for this process tree")


def summary(record):
    """Project only previously verified events. Join on PID within this run."""
    events = record.get("work_events", [])
    results = {e["pid"]: e["value"] for e in events if e["kind"] == "result"}
    rows = []
    for event in events:
        if event["kind"] == "begin":
            pid = event["pid"]
            item = record["children"][str(pid)]
            rows.append(dict(task=event["argv"][0], exe=item["exe"], pid=pid,
                             parent_pid=item["parent_pid"], argv=event["argv"], result=results[pid]))
    return rows
