"""Compare complete reports. Exit 1 if either OneStep arm loses a check,
introduces a critical error or transfer, or fails to reduce uncached input
and combined input plus output across the matched tasks. A measures drift.
"""
import argparse
import json
from pathlib import Path

from report import compare, read


def criteria(row):
    checks = [row["passed"]] if row["case"] == "spacing-only" else row["checks"]
    if not isinstance(checks, list) or not checks or not all(
            type(v) is bool for v in [*checks, row["critical"], row["transfer"], row["passed"]]):
        raise ValueError("Invalid judgments")
    if row["omissions"] != checks.count(False) or row["passed"] != (
            all(checks) and not row["critical"] and not row["transfer"]):
        raise ValueError("Inconsistent judgments")
    if (not all(type(row[k]) is int and row[k] >= 0 for k in ("input", "output", "uncached", "cached"))
            or row["input"] != row["cached"] + row["uncached"]):
        raise ValueError("Inconsistent usage")
    return checks


def assess(before, after):
    if before["plan_sha256"] == after["plan_sha256"]:
        raise ValueError("Supply distinct runs")
    compare(before, after)  # Same rubric, tasks, declared runtime and scorer. Fully scored pairs only.
    previous = {(r["arm"], r["case"], r["repeat"]): r for r in before["trials"]}
    if len({(case, repeat) for _, case, repeat in previous}) != after["matched"]:
        raise ValueError("Incomplete task triples")
    results = {}
    for arm in "ABC":
        lost, higher = [], []
        totals = {metric: [0, 0] for metric in ("input", "uncached", "output", "input_plus_output")}
        rows = [r for r in after["trials"] if r["arm"] == arm]
        if len(rows) != after["matched"]:
            raise ValueError("Incomplete arm")
        for row in rows:
            old = previous[arm, row["case"], row["repeat"]]
            label = f"{row['case']} #{row['repeat']}"
            first, second = criteria(old), criteria(row)
            if len(first) != len(second):
                raise ValueError("Checklist changed")
            for index, (was, now) in enumerate(zip(first, second), 1):
                if was and not now:
                    lost.append(f"{label} check {index}")
            for flag in ("critical", "transfer"):
                if row[flag] and not old[flag]:
                    lost.append(f"{label} new {flag}")
            if row["uncached"] > old["uncached"]:
                higher.append(label)
            for i, trial in enumerate((old, row)):
                for metric in totals:
                    totals[metric][i] += (trial["input"] + trial["output"]
                                          if metric == "input_plus_output" else trial[metric])
        reduced = all(totals[k][1] < totals[k][0] for k in ("uncached", "input_plus_output"))
        results[arm] = dict(regressions=lost, totals_before_after=totals,
                            uncached_increases=higher, reduced=reduced)
    ok = all(results[k]["reduced"] and not results[k]["regressions"] for k in "BC")
    return dict(ok=ok, arms=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        result = assess(read(args.before), read(args.after))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
