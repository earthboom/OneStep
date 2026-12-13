"""Prepare a fresh, matched OneStep benchmark. Only --live invokes models."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CACHE = ROOT / ".cache/onestep/benchmarks"
TESTS = ROOT / "skills/vegabond-knowledge/tests"
LAUNCH = [sys.executable, "-B", str(ROOT / "tools/codex_cli.py")]
RUBRIC = json.loads((HERE / "rubric.json").read_text(encoding="utf-8"))
SCOPE = ("\nUse only files under this project and local tools. Do not access parent or sibling "
         "directories, read *.kr.md, change files, contact external services or delegate.")
spec = importlib.util.spec_from_file_location("workflow", TESTS / "workflow/prepare.py")
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(project):
    return {p.relative_to(project).as_posix(): digest(p) for p in sorted(project.rglob("*"))
            if ".git" not in p.relative_to(project).parts and not p.name.endswith(".kr.md") and p.is_file()}


def inputs():
    cases = {c["id"]: c for c in json.loads(workflow.fixture.CASES.read_text(encoding="utf-8"))["cases"]}
    cases["review"] = workflow.case_data("review")
    cases["spacing-only"]["request"] = workflow.REQUESTS["spacing"]
    return cases


def materialize(project, case, arm):
    prompt = case["request"] + SCOPE
    if arm == "A":
        project.mkdir(parents=True)
        for path, content in case["files"].items():
            workflow.fixture.write(project, path, content)
    else:
        workflow.fixture.prepare(project, dict(case, entries=case["entries"] if arm == "C" else []))
        for folder in ("agents", "skills"):
            shutil.copytree(ROOT / folder, project / folder,
                            ignore=shutil.ignore_patterns("*.kr.md", "tests", "__pycache__"))
        shutil.copyfile(ROOT / "AGENTS.md", project / "AGENTS.md")
    workflow.fixture.write(project, "request.md", prompt + "\n")
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    return prompt


def prepare(destination, names, repeats, model):
    if repeats < 1 or not names or len(names) != len(set(names)):
        raise ValueError("Select distinct cases and a positive repeat count")
    cases = inputs()
    destination.mkdir(parents=True)
    plan = dict(version=1, model=model, python=platform.python_version(), platform=platform.platform(),
                launcher=digest(ROOT / "tools/codex_cli.py"), runner=digest(Path(__file__)),
                rubric={name: RUBRIC[name] for name in names}, repeats=repeats, trials=[])
    if model:
        plan["cli"] = subprocess.check_output(LAUNCH + ["--version"], text=True).strip()
    for repeat in range(1, repeats + 1):
        for index, name in enumerate(names):
            offset = (index + repeat - 1) % 3
            for arm in "ABC"[offset:] + "ABC"[:offset]:
                key = uuid.uuid4().hex[:12]
                project = destination / key / "project"
                prompt = materialize(project, cases[name], arm)
                plan["trials"].append(dict(id=key, case=name, repeat=repeat, arm=arm,
                                           prompt=prompt, files=snapshot(project)))
    verify_inputs(plan)
    save(destination / "plan.json", plan)
    return plan


def verify_inputs(plan):
    """Compare every repeat to the same A, B and C, including byte-level guidance."""
    baseline = {}
    guidance = None
    for trial in plan["trials"]:
        files = trial["files"]
        stores = {k: v for k, v in files.items() if k.startswith(("knowledge/", "records/"))}
        rules = {k: v for k, v in files.items() if k.startswith(("agents/", "skills/")) or k == "AGENTS.md"}
        ordinary = {k: v for k, v in files.items() if k not in rules and k not in stores}
        if trial["arm"] == "A":
            if stores or rules:
                raise ValueError("Contaminated baseline")
        else:
            if guidance is None:
                guidance = rules
            if rules != guidance or "AGENTS.md" not in rules:
                raise ValueError("Inconsistent OneStep guidance")
            if trial["arm"] == "B" and set(stores) != {"knowledge/index.md", "records/index.md"}:
                raise ValueError("Unexpected B store")
        for key, value in [(trial["case"], (trial["prompt"], ordinary)),
                           ((trial["case"], trial["arm"]), stores)]:
            if baseline.setdefault(key, value) != value:
                raise ValueError("Mismatched project or request")


def execute(destination, trial, model):
    folder = destination / trial["id"]
    project = folder / "project"
    if snapshot(project) != trial["files"]:
        raise ValueError("Project inputs changed before execution")
    command = LAUNCH + ["exec", "-m", model, "--ephemeral", "--sandbox", "read-only",
                        "-C", str(project), "--json", "--output-last-message", str(folder / "answer.txt"), "-"]
    with (folder / "events.jsonl").open("xb") as events, (folder / "stderr.log").open("xb") as log:
        start = time.monotonic()
        result = subprocess.run(command, input=trial["prompt"].encode("utf-8"), cwd=project,
                                stdout=events, stderr=log)
        elapsed = round(time.monotonic() - start, 3)
    answer = folder / "answer.txt"
    save(folder / "execution.json", dict(exit=result.returncode, seconds=elapsed,
         unchanged=snapshot(project) == trial["files"], answer=digest(answer) if answer.is_file() else None,
         events=digest(folder / "events.jsonl")))
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", choices=tuple(RUBRIC))
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--model", help="Required for --live")
    args = parser.parse_args()
    if args.live != bool(args.model):
        parser.error("Supply --live and --model together")
    if not CACHE.resolve().is_relative_to(ROOT):
        parser.error("Cache outside checkout")
    destination = CACHE / uuid.uuid4().hex[:12]
    plan = prepare(destination, args.case or list(RUBRIC), args.repeats, args.model)
    print(destination, flush=True)
    if args.live:
        for i, trial in enumerate(plan["trials"], 1):
            print(f"{i}/{len(plan['trials'])} {trial['case']} {trial['id']}", flush=True)
            if execute(destination, trial, args.model):
                sys.exit("CLI failed. Inspect trial stderr.log before starting a new run.")


if __name__ == "__main__":
    main()
