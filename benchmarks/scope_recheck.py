"""Retest only the revised paragraph on the six scope tasks, outside the paired comparison."""
import argparse
from pathlib import Path

import check_interpretation as check
import interpretation as bench
import report
import run


def prepare(folder, live=False):
    plan = bench.prepare(folder, live=live, scope=True)
    plan["trials"] = [t for t in plan["trials"] if t["arm"] == "new"]
    plan["guides"].pop("old")
    plan["followup"] = run.digest(Path(__file__))
    run.save(folder / "plan.json", plan)
    return plan


def audit(folder, pin, ratings=None):
    plan = check.validate(folder, pin, followup=run.digest(Path(__file__)))
    rows = check.collect(folder, plan)
    if ratings is None:
        run.save(folder / "blind.json", check.blind(rows))
        return
    cases = {c["id"]: c for c in plan["cases"]}
    grades = report.read(ratings)
    if set(grades) != {r["id"] for r in rows}:
        raise ValueError("Rate all 18 responses")
    for r in rows:
        r["score"] = check.grade(cases[r["case"]], r, grades[r["id"]])
    data = dict(plan=pin, guide=plan["guides"]["new"], model=plan["model"], cli=plan["cli"],
                source=plan["source"], rubric=plan["rubric"], summary=check.summary(rows), trials=rows)
    run.save(folder / "scope-recheck.json", data)
    print(data["summary"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--pin")
    parser.add_argument("--ratings", type=Path)
    args = parser.parse_args()
    path = args.folder.resolve()
    if args.pin:
        audit(path, args.pin, args.ratings)
    elif args.ratings:
        parser.error("Ratings require a pinned plan")
    else:
        manifest = prepare(path, args.live)
        print("Frozen plan", run.digest(path / "plan.json"), flush=True)
        if args.live:
            bench.execute(path, manifest)
