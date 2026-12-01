"""Recompute the blind paired query-check totals."""
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def analyze():
    observations = read("observations.json")
    for name, digest in observations["frozen"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name
    for name, ext in (("protocol", ".md"), ("fixtures", ".json")):
        assert observations["frozen"][name + ext] == observations["design"][name]
    fixtures = read("fixtures.json")
    scores = read("ratings.json")["final"]
    packets = {p["id"]: p for p in read("packets.json")}
    runs = observations["runs"]
    assert len(runs) == len(scores) == len(packets) == 2 * len(fixtures)
    assert set(scores) == set(packets) == {r["id"] for r in runs}
    assert {(r["case"], r["arm"]) for r in runs} == {
        (c, arm) for c in fixtures for arm in ("before", "after")
    }
    result = {}
    for kind in ("settled", "high"):
        result[kind] = {}
        for arm in ("before", "after"):
            selected = [r for r in runs if r["arm"] == arm and fixtures[r["case"]]["kind"] == kind]
            assert all(packets[r["id"]]["case"] == r["case"] for r in selected)
            marks = [scores[r["id"]] for r in selected]
            result[kind][arm] = {
                "sessions": len(marks),
                "duplicate_positive": sum(bool(s["duplicates"]) for s in marks),
                "duplicate_steps": sum(len(s["duplicates"]) for s in marks),
                "uncertain_steps": sum(len(s["uncertain_steps"]) for s in marks),
                "artifact_correct": sum(s["correct"] for s in marks),
                "participant_verification": sum(s["verified"] for s in marks),
                "high_risk_exploration": sum(s["alternative"] for s in marks) if kind == "high" else None,
            }
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
