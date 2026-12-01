"""Verify the frozen inputs and summarize the paired Scout stop-rule check."""
import hashlib
import json
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def count(rows, field):
    known = [r[field] for r in rows if r[field] is not None]
    return f"{sum(known)}/{len(known)}" if known else None


def summarize(pairs, time_field):
    observed = [(p["before"][time_field], p["after"][time_field]) for p in pairs]
    observed = [(b, a) for b, a in observed if b is not None and a is not None]
    if not observed:
        return None
    return {
        "pairs": len(observed),
        "before": round(median(b for b, _ in observed), 3),
        "after": round(median(a for _, a in observed), 3),
        "paired_change": round(median(a - b for b, a in observed), 3),
    }


def analyze():
    observations = read("observations.json")
    for name, digest in observations["frozen"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    for name, ext in (("protocol", ".md"), ("fixtures", ".json")):
        assert observations["frozen"][name + ext] == observations["design"][name]
    grades = read("ratings.json")["final"]
    fixtures = read("fixtures.json")
    cases = {case: {} for case in fixtures}
    runs = observations["runs"]
    assert len(runs) == len(grades) == 2 * len(cases)
    assert set(grades) == {r["id"] for r in runs} == {p["id"] for p in read("packets.json")}
    for r in runs:
        assert r["arm"] not in cases[r["case"]]
        cases[r["case"]][r["arm"]] = {**r, **grades[r["id"]]}
    result = {}
    for kind in ("settled", "high"):
        pairs = [p for case, p in cases.items() if fixtures[case]["kind"] == kind]
        metrics = {}
        for arm in ("before", "after"):
            rows = [p[arm] for p in pairs]
            metrics[arm] = {f: count(rows, f) for f in ("success", "excess", "alternative")}
        metrics["seconds"] = summarize(pairs, "seconds")
        metrics["after_read_seconds"] = summarize(pairs, "remaining_seconds")
        result[kind] = metrics
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
