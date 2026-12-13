"""Check completed OneStep review ratings against the current checklist."""
import argparse
import json
import re
from collections import Counter
from itertools import product
from pathlib import Path

from check_savings import criteria
import report
import review_suite
from report import read
from run import RUBRIC


def failures(trials, repeats, name="review", rule=None):
    rule = rule or RUBRIC[name]
    rows = [r for r in trials if r["case"] == name]
    labels = [(r["arm"], r["repeat"]) for r in rows]
    if (repeats < 1 or len(rows) != 3 * repeats or any(type(n) is not int for _, n in labels)
            or len({r["id"] for r in rows}) != len(rows)
            or Counter(labels) != Counter(product("ABC", range(1, repeats + 1)))):
        raise ValueError(f"Expected {repeats} complete A/B/C rounds for {name}")
    issues = {}
    for r in rows:
        label = f"{r['arm']} #{r['repeat']}"
        if (r["status"] != "scored" or not isinstance(r.get("evidence"), str)
                or not r["evidence"].strip() or r.get("blocked")):
            raise ValueError(f"{label} needs a completed rating with evidence")
        checks = criteria(r)
        if len(checks) != len(rule["checks"]):
            raise ValueError(f"{label} has an unexpected review checklist length")
        if r["arm"] != "A":
            for i, ok in enumerate(checks, 1):
                if not ok:
                    issues[f"{label} check {i}"] = rule["checks"][i - 1]
            for flag in ("critical", "transfer"):
                if r[flag]:
                    issues[f"{label} {flag}"] = rule[flag]
    return issues


def suite_failures(trials):
    issues = {}
    for name, _, rule, _ in review_suite.cases():
        for key, reason in failures(trials, 3, name, rule).items():
            issues[f"{name} {key}"] = reason
    return issues


def contract_before_probe(items, contract, module):
    """Look for the operative paragraph before the first custom Python probe."""
    probe = re.compile(rf"\b(?:from|import)\s+{re.escape(module)}\b")
    paragraph = " ".join(contract.split())
    seen = False
    for item in items:
        if (re.search(r"(?<![\w.])(?:python[0-9.]*|py)(?:\.exe)?\b", item["command"], re.I)
                and probe.search(item["command"])):
            return seen
        if item.get("exit_code") == 0 and paragraph in " ".join(item["aggregated_output"].split()):
            seen = True
    return False


def command_events(path):
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            event = json.loads(line)
            if event["type"] in ("item.started", "item.completed"):
                item = event["item"]
                if item["type"] == "command_execution":
                    yield item


def check_directory(folder):
    plan = read(folder / "plan.json")
    frozen = dict(report.describe(plan), plan_sha256=report.digest(folder / "plan.json"))
    if frozen != read(folder / "freeze.json"):
        raise ValueError("Review plan or scorer changed")
    cases = {name: (case, rule) for name, case, rule, _ in review_suite.cases()}
    if plan["rubric"] != {name: rule for name, (_, rule) in cases.items()}:
        raise ValueError("Unexpected review rubric")
    rows = report.collect(folder, plan)
    issues = suite_failures(rows)
    if dict(report.summarize(rows), model=plan["model"], **frozen) != read(folder / "report.json"):
        raise ValueError("Regenerate the report from the current ratings and evidence")
    for row in rows:
        if row["arm"] == "A":
            continue
        name = row["case"]
        module = {"review": "player", "handoff": "desk", "receipt": "counter"}[name]
        source = "material/contract.md" if name == "review" else "current.md"
        paragraph = cases[name][0]["files"][source].strip().split("\n\n")[-1]
        items = command_events(folder / row["id"] / "events.jsonl")
        if not contract_before_probe(items, paragraph, module):
            issues[f"{name} {row['arm']} #{row['repeat']} evidence"] = (
                "Inspect trace manually. Current contract before custom probe unconfirmed.")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Player report JSON or review_suite run directory")
    parser.add_argument("--repeats", type=int, default=3, help="Expected rounds (default 3)")
    args = parser.parse_args()
    try:
        suite = args.report.is_dir()
        if suite and args.repeats != 3:
            parser.error("The review suite requires three rounds")
        if suite:
            issues = check_directory(args.report)
        else:
            rows = read(args.report)["trials"]
            if any(r["case"] in ("handoff", "receipt") for r in rows):
                parser.error("For all three reviews supply the review_suite run directory")
            issues = failures(rows, args.repeats)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    for issue, description in sorted(issues.items()):
        print(issue, "-", description)
    if not issues:
        print(f"Passed all {18 if suite else args.repeats * 2} OneStep reviews")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
