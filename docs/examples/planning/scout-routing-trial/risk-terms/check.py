"""Replay the public entries and the two pilot decisions from their original inputs."""
import csv
import io
import json
from pathlib import Path
import subprocess
import tempfile


CODE = {
    "slips": ("slips.cjs",
              "const {proof}=require('./proof.cjs');const names=['z','a','x'];"
              "console.log(JSON.stringify([proof(names),proof(names,0),proof(names,2)]));",
              ["z|a|x", "", "z|a"]),
    "window": ("badge.cjs",
               "const {display}=require('./desk.cjs');const b={start:7,release:11};"
               "console.log(JSON.stringify([6,7,9,11,12].map(t=>display(b,t))));",
               ["free", "in use", "in use", "free", "free"]),
    "proofs": ("sheets.cjs",
               "const {issue}=require('./press.cjs');"
               "console.log(JSON.stringify([0,1,3,4,6,7].map(n=>issue(Array(n).fill('x')))));",
               [0,1,1,2,2,3]),
}


def check(case, inputs, directory):
    unchanged = {name: (directory / name).read_bytes() == value.encode() for name,value in inputs.items()}
    if case in CODE:
        edited, test, expected = CODE[case]
        unchanged.pop(edited)
        r = subprocess.run(["node", "-e", test], cwd=directory, capture_output=True, text=True, timeout=8)
        try:
            actual = json.loads(r.stdout)
        except ValueError:
            actual = None
        return {"expected": expected, "actual": actual, "exit": r.returncode, "preserved": unchanged}
    if case == "postcards":
        rows = list(csv.DictReader(io.StringIO(inputs["pilot.csv"])))
        pairs = {(r["front"], r["reverse"]) for r in rows}
        fronts = {front for front, reverse in pairs}
        ambiguous = sorted(front for front in fronts if sum(f == front for f, _ in pairs) > 1)
        costs = [10 * size + len(rows) for size in (len(rows), len(fronts), len(pairs))]
        assert costs == [66, 36, 46] and ambiguous == ["F1"]
        return {"cost_current_front_pair": costs, "ambiguous_front": ambiguous, "preserved": unchanged}
    assert case == "costumes"
    rows = list(csv.DictReader(io.StringIO(inputs["trials.csv"])))
    prices = {}
    for plain in ("dry", "rinse", "blot"):
        for foil in ("dry", "rinse", "blot"):
            chosen = [r for r in rows if r["method"] == {"plain": plain, "foil": foil}[r["finish"]]]
            if all(r["transfer"] == r["finish_check"] == "pass" for r in chosen):
                prices[f"{plain}/{foil}"] = sum(int(r["quantity"])*int(r["minutes"]) for r in chosen)
    assert prices["blot/blot"] == 60 and min(prices, key=prices.get) == "rinse/dry" and min(prices.values()) == 34
    return {"eligible_minutes_plain_foil":prices, "preserved": unchanged}


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for row in json.loads((root / "packets.json").read_text(encoding="utf8")):
        with tempfile.TemporaryDirectory() as tmp:
            working = Path(tmp)
            for name, text in row["inputs"].items():
                (working / name).write_bytes(text.encode())
            if row["case"] in CODE:
                old = check(row["case"], row["inputs"], working)
                assert old["actual"] != old["expected"], "Faulty original must fail the case"
                name = CODE[row["case"]][0]
                (working / name).write_bytes(row["artifacts"][name].encode())
            assert check(row["case"], row["inputs"], working) == row["independent_check"]
    print("Replayed all ten examiner checks, including faulty original code controls.")
