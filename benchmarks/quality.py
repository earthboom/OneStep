"""Frozen first-answer quality comparison. No model calls without --live."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import platform
import shutil
import subprocess
import threading
import uuid

import holdout
import report
import run

SOURCE = run.HERE / "quality.json"
MODEL = holdout.MODEL
REPEATS = 3
LANES = 3


def validate(plan):
    cases = report.read(SOURCE)
    if len(cases) != 7 or len({c["id"] for c in cases}) != 7:
        raise ValueError("Expected seven distinct cases")
    expected = [(c["id"], r+1, "ABC"[(r+i+j) % 3])
                for r in range(REPEATS) for i, c in enumerate(cases) for j in range(3)]
    if [(t["case"], t["repeat"], t["arm"]) for t in plan["trials"]] != expected:
        raise ValueError("Missing or out-of-order trial")
    if len(set(t["id"] for t in plan["trials"])) != len(expected):
        raise ValueError("Duplicate trial ID")
    if plan["rubric"] != {c["id"]: c["rule"] for c in cases}:
        raise ValueError("Changed criteria")
    stripped = []
    for trial in plan["trials"]:
        case = next(c for c in cases if c["id"] == trial["case"])
        if trial["prompt"] != case["request"] + run.SCOPE:
            raise ValueError("Prompt mismatch")
        kit = {k: v for k, v in trial["files"].items() if k.startswith("tools/")}
        if kit != ({} if trial["arm"] == "A" else plan["tools"]):
            raise ValueError("Mismatched tools")
        if trial["arm"] == "C" and not all(any(p.startswith(f"{store}/{case['domain']}/") and
                Path(p).name.startswith(prefix) for p in trial["files"])
                for store, prefix in (("knowledge", "K-"), ("records", "R-"))):
            raise ValueError("Missing history")
        stripped.append(dict(trial, files={k: v for k, v in trial["files"].items() if k not in kit}))
    run.verify_inputs(dict(plan, trials=stripped))


def prepare(folder, live):
    cases = report.read(SOURCE)
    folder.mkdir(parents=True)
    files = sorted(p for p in (run.ROOT/"tools").glob("*.py") if not p.name.startswith("test_"))
    plan = dict(version=1, model=MODEL if live else None, python=platform.python_version(),
                platform=platform.platform(), launcher=run.digest(run.ROOT/"tools/codex_cli.py"),
                runner=run.digest(Path(__file__)), source=run.digest(SOURCE), base_runner=run.digest(run.HERE/"run.py"),
                fixture=run.digest(run.HERE/"holdout.py"), scorer=run.digest(run.HERE/"report.py"),
                tools={"tools/"+p.name: run.digest(p) for p in files},
                rubric={c["id"]: c["rule"] for c in cases}, repeats=REPEATS, lanes=LANES, trials=[])
    if live:
        plan["cli"] = subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip()
    for r in range(REPEATS):
        for i, case in enumerate(cases):
            for j in range(3):
                arm = "ABC"[(i+r+j) % 3]
                key = uuid.uuid4().hex[:12]
                project = folder/key/"project"
                prompt = run.materialize(project, holdout.material(case), arm)
                if arm != "A":
                    (project/"tools").mkdir()
                    for p in files:
                        shutil.copyfile(p, project/"tools"/p.name)
                plan["trials"].append(dict(id=key, case=case["id"], arm=arm, repeat=r+1,
                                           prompt=prompt, files=run.snapshot(project)))
    validate(plan)
    run.save(folder/"plan.json", plan)
    freeze = run.digest(folder/"plan.json")
    run.save(folder/"freeze.json", dict(plan_sha256=freeze))
    print("Frozen", freeze, flush=True)
    return plan


def execute(folder, plan):
    halt = threading.Event()
    locks = {name: threading.Lock() for name in plan["rubric"]}

    def triple(rows):
        with locks[rows[0]["case"]]:
            for t in rows:
                if halt.is_set():
                    return
                try:
                    if run.execute(folder, t, MODEL):
                        raise RuntimeError("CLI failure " + t["id"])
                    report.observe(folder/t["id"])
                except Exception:
                    halt.set()
                    print("Inspect", t["id"], flush=True)
                    raise
                print(t["case"], t["repeat"], "complete", flush=True)

    rows = plan["trials"]
    with ThreadPoolExecutor(max_workers=LANES) as pool:
        list(pool.map(triple, (rows[i:i+3] for i in range(0, len(rows), 3))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Use quota for 63 read-only model sessions")
    args = parser.parse_args()
    if not run.CACHE.resolve().is_relative_to(run.ROOT):
        parser.error("Cache outside checkout")
    folder = run.CACHE/("quality-"+uuid.uuid4().hex[:12])
    print(folder, flush=True)
    plan = prepare(folder, args.live)
    if args.live:
        execute(folder, plan)
