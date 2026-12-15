"""Small, paired read-only check of one guidance change using the same C fixtures."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import shutil
import subprocess
import threading
import uuid

import holdout
import quality
import report
import run


GUIDE = "agents/vegabond-agent.md"
BASELINE = "1d217a81"


def cases():
    old = {c["id"]: c for c in report.read(quality.SOURCE)}
    old["notice"]["rule"]["checks"].append("Keep ticket type generic. No unsupported product or channel.")
    return [old[n] for n in ("notice", "lantern", "dispatch")] + report.read(run.HERE / "intent.json")


def prepare(folder):
    initial = subprocess.check_output(["git", "show", BASELINE + ":" + GUIDE], cwd=run.ROOT)
    current = (run.ROOT / GUIDE).read_bytes()
    if initial.splitlines() == current.splitlines():
        raise ValueError("No treatment difference")
    trials = []
    inputs = cases()
    for i, case in enumerate(inputs):
        for arm in (("old", "new") if i % 2 == 0 else ("new", "old")):
            key = uuid.uuid4().hex[:12]
            project = folder / key / "project"
            prompt = run.materialize(project, holdout.material(case), "C")
            (project / "tools").mkdir()
            for path in (run.ROOT / "tools").glob("*.py"):
                if not path.name.startswith("test_"):
                    shutil.copyfile(path, project / "tools" / path.name)
            if arm == "old":
                (project / GUIDE).write_bytes(initial)
            trials.append(dict(id=key, case=case["id"], arm=arm,
                               files=run.snapshot(project), prompt=prompt))
        a, b = trials[-2:]
        changed = {k for k in a["files"].keys() | b["files"].keys()
                   if a["files"].get(k) != b["files"].get(k)}
        if changed != {GUIDE} or a["prompt"] != b["prompt"]:
            raise ValueError("Unmatched inputs")
    plan = dict(model=holdout.MODEL, baseline=BASELINE, trials=trials,
                rubric={c["id"]: c["rule"]["checks"] for c in inputs})
    run.save(folder / "plan.json", plan)
    run.save(folder / "freeze.json", dict(plan=run.digest(folder / "plan.json")))
    return trials


def execute(folder, trials):
    stop = threading.Event()

    def pair(rows):
        for t in rows:
            if stop.is_set():
                return
            try:
                if run.execute(folder, t, holdout.MODEL):
                    raise ValueError("CLI failure " + t["id"])
                report.observe(folder / t["id"])
            except Exception:
                stop.set()
                raise
            print(t["case"], "complete", flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(pair, [trials[i:i+2] for i in range(0, len(trials), 2)]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Spend quota for 12 read-only model sessions")
    args = parser.parse_args()
    path = run.CACHE / ("intent-" + uuid.uuid4().hex[:12])
    if not path.resolve().is_relative_to(run.ROOT):
        parser.error("Cache outside checkout")
    print(path, flush=True)
    rows = prepare(path)
    if args.live:
        execute(path, rows)
