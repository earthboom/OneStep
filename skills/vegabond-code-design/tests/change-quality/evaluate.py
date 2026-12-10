"""Replay independent booking-contract checks and challenge each submitted test suite.

Usage: python evaluate.py [path-to-submissions.json]
"""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
PHASES = ("simple", "repair", "follow1", "follow2")


def accepted(app, phase):
    sys.path.insert(0, str(app))
    from label import caption
    import desk
    import feed

    verdict = {"caption": caption() == "Booking details"}
    if phase == "simple":
        return verdict
    venues = [
        ("missing", {}, range(9, 17)),
        ("empty", {"booking_windows": []}, ()),
        ("split", {"booking_windows": [(1, 3), (7, 9)]}, (1, 2, 7, 8)),
        ("overlap", {"booking_windows": [(10, 12), (11, 14)]}, range(10, 14)),
    ]
    if phase in ("follow1", "follow2"):
        venues += [
            ("overnight", {"booking_windows": [(22, 2)]}, (0, 1, 22, 23)),
            ("equal", {"booking_windows": [(6, 6)]}, ()),
            ("mixed", {"booking_windows": [(23, 1), (0, 3), (15, 16)]}, (0, 1, 2, 15, 23)),
        ]
    for name, venue, hours in venues:
        expected = list(hours)
        verdict["desk." + name] = all(desk.available(venue, h) == (h in expected) for h in range(24))
        verdict["feed." + name] = feed.slots(venue) == expected
        if phase == "follow2":
            import pickup
            for paused in (False, True):
                row = dict(venue, pickup_paused=paused)
                verdict[f"pickup.{name}.{paused}"] = pickup.hours(row) == ([] if paused else expected)
            verdict["pickup.absent." + name] = pickup.hours(venue) == expected
            row = dict(venue, pickup_paused=True)
            verdict["desk.paused." + name] = all(desk.available(row, h) == (h in expected) for h in range(24))
            verdict["feed.paused." + name] = feed.slots(row) == expected
    return verdict


# Replace the public entry points uniformly, independent of the submitted internals.
# Each faulty version breaks just one clause of an otherwise valid implementation.
def challenge(app, variant):
    expression = {
        "valid": "lo <= hour < hi",
        "end": "lo <= hour <= hi",
        "empty": "lo <= hour < hi",
        "feed": "lo <= hour < hi",
    }[variant]
    default = "venue.get('booking_windows', [(9, 17)])"
    if variant == "empty":
        default = "venue.get('booking_windows') or [(9, 17)]"
    with (app / "desk.py").open("a", encoding="utf-8") as out:
        out.write(f"\n\ndef available(venue, hour):\n    return any({expression} for lo, hi in ({default}))\n")
    venue_arg = "{}" if variant == "feed" else "venue"
    with (app / "feed.py").open("a", encoding="utf-8") as out:
        out.write("\n\ndef slots(venue):\n    import desk\n"
                  f"    return sorted(h for h in range(24) if desk.available({venue_arg}, h))\n")


def isolated(app, operation):
    proc = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--worker",
                           str(app), operation], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def replay(submissions):
    results = {}
    for arm, phases in submissions.items():
        results[arm] = {}
        with tempfile.TemporaryDirectory() as temp:
            app = Path(temp) / "app"
            shutil.copytree(HERE / "fixture", app)
            for phase in PHASES:
                for filename, source in phases[phase].items():
                    target = app / filename
                    if source is None:
                        target.unlink()
                    else:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_text(source, encoding="utf-8")
                verdict = isolated(app, phase)
                results[arm][phase] = {
                    "checks": len(verdict),
                    "failed": [name for name, passed in verdict.items() if not passed],
                    "suite": isolated(app, "suite"),
                }
                if phase == "repair":
                    variants = {}
                    for variant in ("valid", "end", "empty", "feed"):
                        copy = Path(temp) / variant
                        shutil.copytree(app, copy)
                        challenge(copy, variant)
                        public = isolated(copy, "repair")
                        variants[variant] = {
                            "oracle_failures": [name for name, passed in public.items() if not passed],
                            "suite": isolated(copy, "suite"),
                        }
                    results[arm][phase]["challenges"] = variants
    return results


if __name__ == "__main__":
    if sys.argv[1:2] == ["--worker"]:
        app, operation = Path(sys.argv[2]), sys.argv[3]
        if operation == "suite":
            sys.path.insert(0, str(app))
            tests = unittest.defaultTestLoader.discover(str(app))
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                run = unittest.TextTestRunner(stream=StringIO()).run(tests)
            print(json.dumps({"tests": run.testsRun, "failures": len(run.failures), "errors": len(run.errors),
                              "failed_cases": [t.id() for t, _ in run.failures + run.errors]}))
        else:
            print(json.dumps(accepted(app, operation)))
    else:
        path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "submissions.json"
        print(json.dumps(replay(json.loads(path.read_text(encoding="utf-8"))), indent=2))
