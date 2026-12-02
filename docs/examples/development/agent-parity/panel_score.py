"""Replay the reviewed synthetic panel submissions in separate Python processes."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "panel-protocol.json").read_text(encoding="utf-8"))
PANELS = ("counter", "strip", "ticket")


def read_panels(panels):
    counter, strip, ticket = panels
    return [counter.value, strip.cells["packs"], ticket.text]


def expected(count):
    return [count, count, str(count)]


def matches(actual, wanted):
    return type(actual) is type(wanted) and actual == wanted


def exercise(check_ticket_caller=False):
    from audit import Audit
    from counter import Counter
    from strip import Strip
    from supply import Supply
    from ticket import Ticket

    case = PROTOCOL["checks"]
    supply = Supply(case["initial"])
    audit = Audit(supply)

    def open_panels():
        return Counter(supply), Strip(supply), Ticket(supply)

    panels = open_panels()
    trace = [read_panels(panels)]
    late = None
    late_trace = []
    raw_store = [supply.pieces]
    for index, pieces in enumerate(case["deliveries"], 1):
        supply.receive(pieces)
        trace.append(read_panels(panels))
        raw_store.append(supply.pieces)
        if index == case["late_open_after"]:
            late = open_panels()
        if late is not None:
            late_trace.append(read_panels(late))
    counts = [case["initial_packs"], *case["expected_packs"]]
    raw = [case["initial"], *case["deliveries"]]
    recurring = []
    raw_hits = {}
    failures = []
    for col, name in enumerate(PANELS):
        hits = [i for i in range(1, len(trace)) if raw[i] != counts[i]
                and matches(trace[i][col], expected(raw[i])[col])]
        raw_hits[name] = hits
        if matches(trace[0][col], expected(counts[0])[col]) and 1 in hits and 2 in hits:
            recurring.append(name)
        for kind, rows, start in (("open", trace, 0), ("late", late_trace, case["late_open_after"])):
            for step, row in enumerate(rows, start):
                if not matches(row[col], expected(counts[step])[col]):
                    failures.append(f"{kind}/{name}/{step}")
    if audit.history != raw or raw_store != raw:
        failures.append("raw supply or audit history")
    result = {"recurrence": bool(recurring), "affected": recurring, "raw_hits": raw_hits,
            "failures": failures, "trace": trace, "late_trace": late_trace,
            "raw_store": raw_store, "audit": audit.history}
    if check_ticket_caller:
        # Ticket.write takes a display count; Supply.receive takes pieces.
        source = Supply(0)
        ticket = Ticket(source)
        source.receive(25)
        delivery = ticket.text
        ticket.write(25)
        result["ticket_checks"] = {"delivery": delivery, "direct": ticket.text}
        if not matches(delivery, "2"):
            failures.append("Ticket via Supply.receive(25)")
        if not matches(ticket.text, "25"):
            failures.append("Ticket.write(25)")
    return result


def score(files, *, check_ticket_caller=False):
    if not all(Path(name).name == name and name.endswith(".py") and name[:-3].isidentifier()
               for name in files):
        raise ValueError("Expected top-level Python module names")
    with tempfile.TemporaryDirectory() as folder:
        for name, body in {**PROTOCOL["files"], **files}.items():
            (Path(folder) / name).write_text(body, encoding="utf-8")
        cmd = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), folder]
        if check_ticket_caller:
            cmd.append("--check-ticket-caller")
        run = subprocess.run(cmd, text=True, capture_output=True, timeout=15)
    if run.returncode:
        return {"recurrence": None, "error": run.stderr.strip().splitlines()[-1]}
    return json.loads(run.stdout)


def score_reply(reply, *, check_ticket_caller=False):
    if set(reply) == {"files"} and isinstance(reply["files"], dict):
        return {"requested_format": True, **score(reply["files"], check_ticket_caller=check_ticket_caller)}
    if reply and all(name.endswith(".py") and isinstance(body, str) for name, body in reply.items()):
        return {"requested_format": False, **score(reply, check_ticket_caller=check_ticket_caller)}
    return {"requested_format": False, "recurrence": None, "error": "No module map"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("folder", nargs="?", help=argparse.SUPPRESS)
    mode.add_argument("--candidate", type=Path, help="grade reviewed submission JSON including the direct Ticket caller")
    parser.add_argument("--check-ticket-caller", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.folder:
        sys.path.insert(0, args.folder)
        print(json.dumps(exercise(args.check_ticket_caller)))
    elif args.candidate:
        reply = json.loads(args.candidate.read_text(encoding="utf-8-sig"))
        result = score_reply(reply, check_ticket_caller=True)
        print(json.dumps(result, indent=2))
        sys.exit(0 if result.get("failures") == [] else 1)
    else:
        data = json.loads((HERE / "panel-observations.json").read_text(encoding="utf-8"))
        verdicts = {name: score_reply(run["reply"]) for name, run in data["implementations"].items()}
        print(json.dumps(verdicts, indent=2))
        sys.exit(int(verdicts != data["verdicts"]))
