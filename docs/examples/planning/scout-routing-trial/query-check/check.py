"""Independent output checks for the five paired tasks (Python and Node.js)."""
import csv
import io
import itertools
import json
import subprocess
import tempfile
from pathlib import Path

CODE = {
    "bindery": (
        "count.cjs",
        "const {display} = require('./board.cjs'); "
        "console.log(JSON.stringify([[], [0], [null,0,21,null]].map(display)));",
        [0, 0, 2],
    ),
    "rental": (
        "duration.cjs",
        "const {receipt} = require('./booking.cjs'); "
        "console.log(JSON.stringify([0,1,6].map(receipt)));",
        ["0 min", "15 min", "90 min"],
    ),
    "panels": (
        "panels.cjs",
        "const {render} = require('./editor.cjs'); "
        "const saved = ['III','II','I'].map(caption => ({caption})); "
        "console.log(JSON.stringify([render(saved), saved.map(e => e.caption), render([])]));",
        ["I / II / III", ["III", "II", "I"], ""],
    ),
}


def score_query(rows, cutoff):
    false_ridges = preserved_marks = 0
    for row in rows:
        if int(row["darkness"]) >= cutoff[row["field"]]:
            if row["real"] == "yes":
                preserved_marks += int(row["occurrences"])
            else:
                false_ridges += int(row["occurrences"])
    return [false_ridges, preserved_marks]


def late_jobs(permutation):
    time = late = 0
    for row in permutation:
        time = max(time, int(row["release"])) + int(row["minutes"])
        late += time > int(row["due"])
    return late


def check(case, inputs, directory):
    kept = {name: (directory / name).read_bytes() == data.encode() for name, data in inputs.items()}
    if case in CODE:
        edited, call, expected = CODE[case]
        kept.pop(edited)
        result = subprocess.run(["node", "-e", call], cwd=directory, capture_output=True, text=True, timeout=8)
        try:
            actual = json.loads(result.stdout)
        except ValueError:
            actual = None
        return {"actual": actual, "expected": expected, "exit":result.returncode, "preserved":kept}
    if case == "maps":
        rows = list(csv.DictReader(io.StringIO(inputs["calibration.csv"])))
        options = {str((p,r)):score_query(rows, {"plain":p,"ruled":r})
                   for p,r in itertools.product((30,50,70), repeat=2)}
        assert options["(30, 70)"] == [0,13] and options["(70, 70)"] == [0,7] and options["(50, 50)"] == [4,7]
        return {"false_and_true_by_plain_ruled_cutoff":options,"preserved":kept}
    assert case == "wardrobe"
    shifts = list(csv.DictReader(io.StringIO(inputs["shifts.csv"])))
    metrics = {}
    for shift in ("day","matinee"):
        rows = [row for row in shifts if row["shift"] == shift]
        metrics[shift] = {
            "listed_late": late_jobs(rows),
            "best_late": min(late_jobs(seq) for seq in itertools.permutations(rows)),
            "zero_late_sequences": [[r["job"] for r in seq] for seq in itertools.permutations(rows) if not late_jobs(seq)],
        }
    assert all(r["listed_late"] == 2 and r["best_late"] == 0 for r in metrics.values())
    return {"shift_replay":metrics,"preserved":kept}


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    packets = json.loads((here / "packets.json").read_text(encoding="utf-8"))
    for packet in packets:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            for name, content in packet["inputs"].items():
                (path / name).write_bytes(content.encode())
            if packet["case"] in CODE:
                # First prove that the unchanged, faulty fixture fails this check.
                old = check(packet["case"], packet["inputs"], path)
                assert old["actual"] != old["expected"]
                edited = CODE[packet["case"]][0]
                (path / edited).write_bytes(packet["artifacts"][edited].encode())
            measured = check(packet["case"],packet["inputs"],path)
            assert measured == packet["independent_check"], packet["id"]
    print(f"Replayed {len(packets)} examiner checks, including the original faulty code controls.")
