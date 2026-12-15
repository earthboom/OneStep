"""Audit paired intent trials, show unlabeled answers or summarize manual judgments."""
import argparse
import json
from pathlib import Path
import re
from statistics import mean

import intent
import report
import run


def inspect(folder):
    if run.digest(folder / "plan.json") != report.read(folder / "freeze.json")["plan"]:
        raise ValueError("Changed plan")
    plan = report.read(folder / "plan.json")
    cases = intent.cases()
    wanted = [(c["id"], arm) for i, c in enumerate(cases)
              for arm in (("old", "new") if i % 2 == 0 else ("new", "old"))]
    rows = plan["trials"]
    if [(r["case"], r["arm"]) for r in rows] != wanted:
        raise ValueError("Incomplete comparison")
    if len({r["id"] for r in rows}) != len(rows) or any(not re.fullmatch("[0-9a-f]{12}", r["id"]) for r in rows):
        raise ValueError("Bad identifiers")
    if plan["rubric"] != {c["id"]: c["rule"]["checks"] for c in cases}:
        raise ValueError("Changed criteria")
    profiles = {}
    for case, a, b in zip(cases, rows[::2], rows[1::2]):
        if a["prompt"] != b["prompt"] or a["prompt"] != case["request"] + run.SCOPE:
            raise ValueError("Request mismatch")
        left, right = a["files"], b["files"]
        diff = {k for k in left.keys() | right.keys() if left.get(k) != right.get(k)}
        if diff != {intent.GUIDE}:
            raise ValueError("Unmatched inputs")
        for t in (a, b):
            sha = t["files"][intent.GUIDE]
            if profiles.setdefault(t["arm"], sha) != sha:
                raise ValueError("Inconsistent treatment")
    return plan, profiles


def guide_observed(path):
    guide = (path / "project" / intent.GUIDE).read_text(encoding="utf-8").strip()
    with (path / "events.jsonl").open(encoding="utf-8-sig") as stream:
        for event in map(json.loads, stream):
            if event["type"] != "item.completed":
                continue
            item = event["item"]
            # A later command in the same shell may fail after printing the whole guide.
            if item["type"] == "command_execution" and guide in item["aggregated_output"].replace("\r", ""):
                return True
    return False


def collect(folder, ratings=None):
    plan, profiles = inspect(folder)
    if ratings is not None and set(ratings) != {t["id"] for t in plan["trials"]}:
        raise ValueError("Incomplete ratings")
    results = []
    seen = 0
    for t in sorted(plan["trials"], key=lambda x: x["id"]):
        key = t["id"]
        path = folder / key
        if run.snapshot(path / "project") != t["files"]:
            raise ValueError("Input drift " + key)
        metrics, answer = report.observe(path)
        seen += guide_observed(path)
        checks = plan["rubric"][t["case"]]
        if ratings is None:
            print(key, t["case"], len(answer), *checks, answer, sep="\n")
            continue
        bits, _, reason = ratings[key].partition(" ")
        if len(bits) != len(checks) or set(bits) - set("01") or not reason.strip():
            raise ValueError("Expected one bit per criterion and evidence for " + key)
        results.append(dict(id=key, case=t["case"], arm=t["arm"], checks=bits,
                            passed="0" not in bits, evidence=reason, characters=len(answer),
                            execution=run.digest(path / "execution.json"), **metrics))
    if ratings is None:
        return
    summary = {}
    for arm in ("old", "new"):
        sample = [t for t in results if t["arm"] == arm]
        summary[arm] = dict(passed=sum(t["passed"] for t in sample),
                            checks=sum(t["checks"].count("1") for t in sample),
                            total_checks=sum(len(t["checks"]) for t in sample),
                            tokens=round(mean(t["input"] + t["output"] for t in sample), 1),
                            uncached=round(mean(t["uncached"] for t in sample), 1),
                            seconds=round(mean(t["seconds"] for t in sample), 2))
    return dict(guide_in_public_output=seen, model=plan["model"], baseline=plan["baseline"], guides=profiles,
                plan=run.digest(folder / "plan.json"), rubric=plan["rubric"], summary=summary, trials=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--ratings", type=Path)
    args = parser.parse_args()
    result = collect(args.folder, report.read(args.ratings) if args.ratings else None)
    if result:
        run.save(args.folder / "intent-result.json", result)
        print(result["summary"])
