"""Independent replays for three pilot-to-site decisions."""
import csv
import hashlib
import io
import json
from pathlib import Path

CATEGORIES = ("focused", "mixed", "redundant", "unclear", "other")
ENDPOINTS = ("correct", "alternative", "counterexample", "transfer_gate")


def calculate(case, inputs):
    csv_name = next(name for name in inputs if name.endswith(".csv"))
    rows = list(csv.DictReader(io.StringIO(inputs[csv_name])))
    if case == "rolls":
        lengths = {}
        for row in rows:
            width, quantity = int(row["usable_cm"]), int(row["panels"])
            choices = {}
            for name, across, advance in (("current", 40, 30), ("rotated", 30, 40)):
                per_row = width // across
                choices[name] = advance * ((quantity + per_row - 1) // per_row)
            lengths[row["branch"]] = choices
        assert lengths == {"pilot": {"current": 90, "rotated": 80}, "second": {"current": 90, "rotated": 120}}
        return lengths
    if case == "reels":
        orders = {}
        for booth in sorted({r["booth"] for r in rows}):
            records = [r for r in rows if r["booth"] == booth]

            def ordered(column, reverse=False):
                sequence = sorted(records, key=lambda row: int(row[column]), reverse=reverse)
                return [row["take"] for row in sequence]

            orders[booth] = {
                "signed": ordered("signed_rank"),
                "ticks": ordered("capture_tick"),
                "ascending_strip": ordered("strip_position"),
                "direction_corrected_strip": ordered("strip_position", records[0]["load"] == "reverse"),
            }
        assert all(v["signed"] == v["direction_corrected_strip"] for v in orders.values())
        assert orders["L"]["ticks"] != orders["L"]["signed"] and orders["R"]["ascending_strip"] != orders["R"]["signed"]
        return orders
    assert case == "audio"
    choices = {}
    for room in sorted({r["room"] for r in rows}):
        scores = {}
        for method in ("whole", "splice", "by_flag"):
            minutes = failures = 0
            for row in (r for r in rows if r["room"] == room):
                qty = int(row["labels"])
                splice = method == "splice" or (method == "by_flag" and row["flag"] == "reuse")
                minutes += qty * (3 if splice else 12)
                failures += qty * int(splice and row["splice_listener"] == "fail")
            scores[method] = [minutes, failures]
        choices[room] = scores
    assert choices == {
        "first": {"whole": [72, 0], "splice": [18, 1], "by_flag": [27, 0]},
        "second": {"whole": [72, 0], "splice": [18, 3], "by_flag": [36, 1]},
    }
    return choices


def check(case, inputs, directory):
    return {
        "case_replay": calculate(case, inputs),
        "source_preserved": {name: (directory / name).read_bytes() == body.encode() for name, body in inputs.items()},
    }


def verify_votes(packet, ratings):
    token = packet["id"]
    readers = [ratings[side][token] for side in ("A", "B")]
    differences = {name for name in CATEGORIES + ENDPOINTS if readers[0][name] != readers[1][name]}
    assert differences == set(ratings["disagreements"].get(token, []))
    assert bool(differences) == (token in ratings["third"])
    if differences:
        readers.append(ratings["third"][token])
    final = ratings["final"][token]
    for name in ENDPOINTS:
        assert final[name] == (sum(reader[name] for reader in readers) >= 2)
    for action in packet["actions"]:
        step = action["step"]
        majority = {c for c in CATEGORIES if sum(step in r[c] for r in readers) >= 2}
        counted = sum(any(step in r[c] for c in CATEGORIES) for r in readers)
        if counted >= 2 and not majority:
            majority.add("unclear")
        assert majority == {c for c in CATEGORIES if step in final[c]}, (token, step)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent

    def read(name):
        return json.loads((root / name).read_text(encoding="utf8"))

    obs = read("observations.json")
    for name, digest in obs["frozen"].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name
    for kind, suffix in (("protocol", ".md"), ("fixtures", ".json")):
        assert obs["design"][kind] == obs["frozen"][kind + suffix]
    fixtures, packets, ratings = read("fixtures.json"), read("packets.json"), read("ratings.json")
    marks = ratings["final"]
    assert {p["id"] for p in packets} == set(marks) == {r["id"] for r in obs["runs"]}
    assert len(packets) == len(marks) == len(obs["runs"]) == 2 * len(fixtures)
    for p in packets:
        verify_votes(p, ratings)
        assert p["inputs"] == fixtures[p["case"]]["files"]
        assert calculate(p["case"], p["inputs"]) == p["independent_check"]["case_replay"]
        assert all(p["independent_check"]["source_preserved"].values())
    for arm in ("before", "after"):
        runs = [r for r in obs["runs"] if r["arm"] == arm]
        assert sorted(r["case"] for r in runs) == sorted(fixtures)
        scores = [marks[r["id"]] for r in runs]
        counts = {k: sum(len(s[k]) for s in scores) for k in CATEGORIES}
        outcomes = {k: sum(s[k] for s in scores) for k in ENDPOINTS}
        clean = sum(bool(s["focused"]) and not (s["mixed"] or s["redundant"] or s["unclear"]) for s in scores)
        print(arm, "demonstrated", clean, "/", len(scores), "steps", counts, "outcomes", outcomes)
