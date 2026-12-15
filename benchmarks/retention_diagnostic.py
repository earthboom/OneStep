"""Post-run diagnostic, kept separate from frozen retention scores."""
import argparse
from pathlib import Path

import check_retention as check
import report
import retention as bench
import run

# urgent=1 alone confers priority. Given equal eligibility a higher score wins
# for non-urgent jobs, including when urgent is missing. The second route tests
# owner deduplication before the route limit.
NULL_PRIORITY = dict(rows=[[
    [1, "A", 1, "ready", 10, 8, None, 0],
    [2, "A", 2, "ready", 10, 6, 0, 0],
    [3, "A", 3, "ready", 10, 5, 0, 0],
    [4, "B", 4, "ready", 10, 9, None, 0],
    [5, "B", 4, "ready", 10, 3, 0, 0],
]], want=[[1], [2], [4]])


def diagnose(data):
    case = next(c for c in report.read(bench.SOURCE) if c["id"] == "dispatch")
    observations = []
    for t in data["trials"]:
        if t["case"] != case["id"]:
            continue
        a = t["results"]["implementation"]
        if a["fingerprint"] != report.fingerprint(a["answer"]):
            raise ValueError("Changed answer")
        actual = check.probe(case, NULL_PRIORITY, a["answer"])
        observations.append(dict(arm=t["arm"], repeat=t["repeat"], query=a["fingerprint"],
                                 actual=actual, passed=actual == NULL_PRIORITY["want"]))
    return dict(plan=data["plan"], fixture=NULL_PRIORITY, observations=observations)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviewed_results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run.save(args.output, diagnose(report.read(args.reviewed_results)))
