"""Recompute the paired pilot summary from the frozen scores and timing key."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
import json

from size import plan, upper_bound


def read(name):
    return json.loads((Path(__file__).parent / name).read_text(encoding="utf-8-sig"))


def aggregate(pairs):
    result = {"tasks": len(pairs)}
    for arm in ("before", "after"):
        rows = [pair[arm] for pair in pairs]
        result[arm] = {
            "passed": sum(r["success"] for r in rows),
            "excess": sum(r["excess"] for r in rows),
            "median_seconds": round(median(r["seconds"] for r in rows), 3),
        }
    result["new_only"] = sum(p["after"]["success"] and not p["before"]["success"] for p in pairs)
    result["old_only"] = sum(p["before"]["success"] and not p["after"]["success"] for p in pairs)
    result["median_paired_seconds"] = round(median(p["after"]["seconds"] - p["before"]["seconds"] for p in pairs), 3)
    return result


def main():
    files = Path(__file__).parent
    study = read("observations.json")
    for name, expected in study["frozen_hashes"].items():
        assert sha256((files/name).read_bytes()).hexdigest() == expected, name
    scores = read("scores.json")
    fixtures = read("fixtures.json")
    paired = defaultdict(dict)
    ids = {p["id"] for p in read("packets.json")}
    assert ids == set(scores) == {r["id"] for r in study["decode"]}
    assert len(ids) == len(study["decode"]) == 12
    for row in study["decode"]:
        assert row["arm"] not in paired[row["case"]]
        score = scores[row["id"]]
        assert type(score["success"]) is bool and type(score["excess"]) is bool
        paired[row["case"]][row["arm"]] = {**score, "seconds":row["seconds"]}
    assert paired.keys() == fixtures.keys()
    results = {}
    for group in ("direct", "check", "explore"):
        group_pairs = [p for case,p in paired.items() if fixtures[case]["kind"] == group]
        assert len(group_pairs) == 2
        results[group] = aggregate(group_pairs)
    all_rows = aggregate(list(paired.values()))
    results["all"] = all_rows
    d = all_rows["old_only"] + all_rows["new_only"]
    q = max(.10, upper_bound(d, len(paired), .10))
    n, power = plan(q)
    results["planning"] = {"discordance_upper90":q, "main_pairs":n, "per_type":n//3, "positive_power":power}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
