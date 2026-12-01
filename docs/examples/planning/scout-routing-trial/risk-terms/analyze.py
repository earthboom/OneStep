"""Recompute session-level blind outcomes and classified search steps."""
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def summarize(rows):
    kinds = ("focused", "mixed", "redundant", "unclear")
    return {
        "sessions": len(rows),
        "focused_only": sum(bool(r["focused"]) and not any(r[k] for k in kinds[1:]) for r in rows),
        "off_risk": sum(bool(r["mixed"] or r["redundant"]) for r in rows),
        "uncertain": sum(bool(r["unclear"]) for r in rows),
        "no_search": sum(not any(r[k] for k in kinds) for r in rows),
        "steps_by_class": {k: sum(len(r[k]) for r in rows) for k in kinds},
        "correct": sum(r["correct"] for r in rows),
        "verified": sum(r["verified"] for r in rows),
        "alternatives": sum(r["alternative"] is True for r in rows) if rows[0]["alternative"] is not None else None,
    }


def analyze():
    obs, fixtures, scores = read("observations.json"), read("fixtures.json"), read("ratings.json")["final"]
    for file, digest in obs["frozen"].items():
        assert hashlib.sha256((HERE / file).read_bytes()).hexdigest() == digest, file
    for name, ext in (("protocol",".md"), ("fixtures",".json")):
        assert obs["frozen"][name + ext] == obs["design"][name]
    runs = obs["runs"]
    packets = {p["id"]:p for p in read("packets.json")}
    assert len(scores) == len(runs) == 2 * len(fixtures)
    assert set(scores) == set(packets) == {r["id"] for r in runs}
    assert {(r["case"],r["arm"]) for r in runs} == {(c,a) for c in fixtures for a in ("before","after")}
    assert all(packets[r["id"]]["case"] == r["case"] for r in runs)
    return {kind:{arm:summarize([scores[r["id"]] for r in runs
                                 if r["arm"] == arm and fixtures[r["case"]]["kind"] == kind])
                  for arm in ("before","after")} for kind in ("settled","high")}


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
