"""Validate a completed holdout against its frozen plan and local evidence."""
import argparse
from collections import Counter
from pathlib import Path

from check_savings import criteria
import holdout
import report
import run


def validate(folder):
    read = report.read
    plan = read(folder / "plan.json")
    frozen = read(folder / "freeze.json")
    if (frozen != dict(report.describe(plan), plan_sha256=run.digest(folder / "plan.json"))
            or plan["source"] != run.digest(holdout.SOURCE)
            or plan["runner"] != run.digest(run.HERE / "holdout.py")
            or plan["base_runner"] != run.digest(run.HERE / "run.py")
            or plan["launcher"] != run.digest(run.ROOT / "tools/codex_cli.py")):
        raise ValueError("Changed plan, source, launcher, runner or scorer")
    cases = read(holdout.SOURCE)
    if (plan["model"] != holdout.MODEL or plan["repeats"] != 3 or len(cases) != 10
            or plan["rubric"] != {c["id"]: c["rule"] for c in cases}):
        raise ValueError("Unexpected model, repetitions or rubric")
    for c in cases:
        rows = [t for t in plan["trials"] if t["case"] == c["id"]]
        if len(rows) != 9 or any(Counter(t["arm"] for t in rows[i::3]) != Counter("ABC")
                                 for i in range(3)):
            raise ValueError("Unbalanced order")
        for row in rows:
            if row["prompt"] != c["request"] + run.SCOPE:
                raise ValueError("Prompt changed")
            if row["arm"] == "A" and set(row["files"]) != set(c["files"]) | {"request.md"}:
                raise ValueError("Unexpected project file")
    data = read(folder / "report.json")
    if any(data[k] != value for k, value in frozen.items()):
        raise ValueError("Report fingerprint mismatch")
    # Collect again to bind the published judgments to retained tool events and ratings.
    rows = report.collect(folder, plan)
    if len(rows) != 90 or any(r["status"] != "scored" for r in rows):
        raise ValueError("Expected 90 completed ratings")
    for row in rows:
        criteria(row)
    expected = dict(report.summarize(rows), model=plan["model"], **frozen)
    if data != expected:
        raise ValueError("Report differs from scored evidence")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        data = validate(args.directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print("Verified 90 scored trials against the local freeze and evidence")
    for name in report.read(holdout.SOURCE):
        rows = [r for r in data["trials"] if r["case"] == name["id"]]
        print(name["id"], *(sum(r["passed"] for r in rows if r["arm"] == a) for a in "ABC"))


if __name__ == "__main__":
    main()
