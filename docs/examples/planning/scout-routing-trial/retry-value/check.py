"""Replay task inputs, verify frozen evidence, and report paired counts and times."""
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENDPOINTS = ("site", "alternative", "counterexample", "authority")
CATEGORIES = ("search", "repeat", "offrisk")


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8-sig"))


def replay(case, files):
    csv_text = next(body for path, body in files.items() if path.endswith(".csv"))
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if case == "freight":
        costs = {}
        for row in rows:
            chargeable = max(int(row["total_actual"]), int(row["total_volume"]) / int(row["divisor"]))
            costs[row["depot"]] = [8 * int(row["cartons"]), 12 + 2 * math.ceil(chargeable)]
        assert costs == {"mainland": [32, 22], "island": [32, 42]}
        return costs
    if case == "maps":
        checks = {}
        for row in rows:
            reference = (int(row["signed_left"]), int(row["signed_right"]))
            directions = ("normal", row["house_tag"], row["section_direction"])
            checks[row["house"] + "-" + row["section"]] = [
                ((1, 4) if direction == "normal" else (4, 1)) == reference for direction in directions
            ]
        assert checks == {"River-A": [True, True, True], "River-B": [True, True, True],
                          "Hill-A": [False, True, True], "Hill-B": [True, False, True]}
        return checks
    assert case == "juries"
    results = {}
    for row in rows:
        # Votes come from the signed audit. Decode individual positions under bulletin J-41.
        basic = "Amber" if row["marked_box"] == "1" else "Blue"
        reverse = "Amber" if basic == "Blue" else "Blue"
        signed = row["signed_choice"]
        layout = row["edition"]
        decoded = {"V": reverse, "N": basic, "U": signed}[layout]
        totals = results.setdefault(row["venue"], [0, 0, 0, 0, 0])
        for i, amount in enumerate([4, 1, 4 if layout == "U" else 1, int(basic != signed), int(decoded != signed)]):
            totals[i] += amount
    assert results == {"Park": [16, 4, 4, 0, 0], "Hall": [16, 4, 10, 2, 0]}
    return results


def check(case, files, root):
    return {"case_replay": replay(case, files),
            "source_preserved": {n: (root / n).read_bytes() == v.encode() for n, v in files.items()}}


def majority(votes, field):
    if field in ENDPOINTS:
        return sum(v[field] for v in votes) >= 2
    counts = [Counter(v[field]) for v in votes]
    # Median multiplicity, including absent votes, handles batched searches.
    return sorted(step for step in set().union(*counts)
                  for _ in range(sorted(c[step] for c in counts)[-2]))


def main():
    obs, ratings = read("observations.json"), read("ratings.json")
    fixtures = read("fixtures.json")
    for name, digest in obs["frozen"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
    for name, suffix in (("protocol", ".md"), ("fixtures", ".json")):
        assert obs["design"][name] == obs["frozen"][name + suffix]
    packets = {p["id"]: p for p in read("packets.json")}
    assert len(packets) == 2 * len(fixtures)
    assert set(packets) == set(ratings["final"]) == {r["id"] for r in obs["runs"]}
    assert {(r["arm"], r["case"]) for r in obs["runs"]} == {
        (arm, case) for arm in ("before", "after") for case in fixtures}
    totals = {"before": Counter(), "after": Counter()}
    for row in sorted(obs["runs"], key=lambda r: (r["case"], r["arm"] != "before")):
        token = row["id"]
        packet = packets[token]
        case = row["case"]
        assert packet["case"] == case and packet["inputs"] == fixtures[case]["files"]
        assert replay(case, packet["inputs"]) == packet["independent_check"]["case_replay"]
        assert all(packet["independent_check"]["source_preserved"].values())
        votes = [ratings[side][token] for side in ("A", "B")]
        diff = [key for key in CATEGORIES + ENDPOINTS if votes[0][key] != votes[1][key]]
        assert set(diff) == set(ratings["disagreements"].get(token, []))
        if diff:
            votes.append(ratings["third"][token])
        score = ratings["final"][token]
        for key in CATEGORIES + ENDPOINTS:
            assert majority(votes, key) == score[key]
        assert not (Counter(score["repeat"]) - Counter(score["search"]))
        assert not (Counter(score["offrisk"]) - Counter(score["search"]))
        shell_time = sum(row["step_seconds"][str(i)] for i in set(score["search"]))
        counts = {key: len(score[key]) for key in CATEGORIES}
        outcomes = {key: score[key] for key in ENDPOINTS}
        total = totals[row["arm"]]
        total.update(counts)
        total.update(outcomes)
        total.update(session_s=row["seconds"], query_command_s=shell_time)
        print(case, row["arm"], counts, "session_s", row["seconds"],
              "query_command_s", round(shell_time, 4), outcomes)
    for arm, total in totals.items():
        print(arm, {key: round(value, 4) for key, value in total.items()})


if __name__ == "__main__":
    main()
