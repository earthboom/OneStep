"""Run only the three published code reviews using their original rotations."""
import argparse
import platform
import subprocess
import uuid
from pathlib import Path

import holdout
import report
import run


def cases():
    # Offset is the original case position within its suite, modulo three.
    yield "review", run.inputs()["review"], run.RUBRIC["review"], 0
    for offset, case in enumerate(report.read(holdout.SOURCE)):
        if case["id"] in ("handoff", "receipt"):
            yield case["id"], holdout.material(case), case["rule"], offset % 3


def prepare(folder, live=False):
    selected = list(cases())
    if [c[0] for c in selected] != ["review", "handoff", "receipt"]:
        raise ValueError("Expected three review cases")
    folder.mkdir(parents=True)
    plan = dict(version=1, model=holdout.MODEL if live else None, python=platform.python_version(),
                platform=platform.platform(), launcher=run.digest(run.ROOT / "tools/codex_cli.py"),
                runner=run.digest(Path(__file__)), base_runner=run.digest(run.HERE / "run.py"),
                holdout_runner=run.digest(run.HERE / "holdout.py"), repeats=3, trials=[],
                rubric={name: rule for name, _, rule, _ in selected})
    if live:
        plan["cli"] = subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip()
    for i in range(3):
        for name, case, _, offset in selected:
            start = (i + offset) % 3
            for arm in "ABC"[start:] + "ABC"[:start]:
                key = uuid.uuid4().hex[:12]
                project = folder / key / "project"
                prompt = run.materialize(project, case, arm)
                plan["trials"].append(dict(id=key, case=name, repeat=i + 1, arm=arm,
                                           files=run.snapshot(project), prompt=prompt))
    run.verify_inputs(plan)
    run.save(folder / "plan.json", plan)
    run.save(folder / "freeze.json", dict(report.describe(plan), plan_sha256=run.digest(folder / "plan.json")))
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Run 27 read-only sessions")
    args = parser.parse_args()
    if not run.CACHE.resolve().is_relative_to(run.ROOT):
        parser.error("Cache outside checkout")
    folder = run.CACHE / uuid.uuid4().hex[:12]
    print(folder, flush=True)
    plan = prepare(folder, args.live)
    if args.live:
        holdout.execute(folder, plan)


if __name__ == "__main__":
    main()
