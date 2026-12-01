"""Replay the frozen submissions and verify the oracle against standard faults."""

import json
import hashlib
from collections import Counter
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent


def evaluate(case, files):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        for name, body in files.items():
            target = (root / name).resolve()
            if not target.is_relative_to(root) or target.suffix != ".py":
                raise ValueError(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf8")
        result = subprocess.run([sys.executable, "-I", "-B", str(HERE / "check.py"),
                                 case, str(root)], capture_output=True, check=True)
        return json.loads(result.stdout)


def check_oracle(fixtures):
    seed = fixtures["board"]["files"]
    base = evaluate("board", seed)
    assert {name for name, passed in base.items() if not passed} == {"stable_lookup_cost"}
    function = """def cards(directory, events):
    cache = {}
    for desk, code in events:
        key = KEY
        if key not in cache:
            cache[key] = directory.lookup(desk, code)
        label = cache[key]
        yield code if label is None else label
"""
    for key, expected in (
        ("code", {"separate_desks", "mid_stream_publish", "unversioned_live_caller"}),
        ("(desk, code)", {"mid_stream_publish", "unversioned_live_caller"}),
        ("(getattr(directory, 'revision', None), desk, code)", {"unversioned_live_caller"}),
    ):
        results = evaluate("board", {**seed, "display.py": function.replace("KEY", key)})
        assert {k for k, passed in results.items() if not passed} == expected, (key, results)
    assert not any(evaluate("label", fixtures["label"]["files"]).values())


def main():
    fixtures = json.loads((HERE / "fixtures.json").read_text(encoding="utf8"))
    check_oracle(fixtures)
    if "--controls-only" in sys.argv:
        print("Seed and three faulty caching strategies verified.")
        return
    report = json.loads((HERE / "observations.json").read_text(encoding="utf8"))
    for file, key in (("fixtures.json", "fixtures_sha256"), ("check.py", "scorer_sha256")):
        assert hashlib.sha256((HERE / file).read_bytes()).hexdigest() == report[key]
    runs = report["runs"]
    assert Counter((run["arm"], run["case"]) for run in runs) == {
        (arm, case): 2 for arm in ("old", "new") for case in ("board", "label")}
    for run in runs:
        first, last = run["phases"]
        assert first["end_ms"] <= first["freeze_ms"] <= last["start_ms"]
        for phase in run["phases"]:
            files = {**fixtures[run["case"]]["files"], **phase["changed_files"]}
            assert evaluate(run["case"], files) == phase["checks"], run["id"]
    print(f"Replayed {len(runs)} paired submissions and verified oracle controls.")


if __name__ == "__main__":
    main()
