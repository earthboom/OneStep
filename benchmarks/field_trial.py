"""Run the first-answer field panel in fresh read-only projects. No answers or rubrics in fixtures."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import random
import secrets
import subprocess

import practical_blind as blind
import report
import run


CASES = Path(__file__).with_name("field_cases.json")
OVERRIDES = ("AGENTS.md", "agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md",
             "skills/vegabond-review/references/code.md",
             "skills/vegabond-review/references/local-review.md")


def guidance(root, commit):
    files = blind.guidance(commit)
    for name in OVERRIDES:
        files[name] = (root / name).read_bytes()
    # The archived three-file treatment predates the bounded implementation route.
    guide = "skills/vegabond-code/references/local-implementation.md"
    if b"../vegabond-code/references/local-implementation.md" in files["skills/vegabond-scout/SKILL.md"]:
        files[guide] = (root / guide).read_bytes()
    for store in ("knowledge", "records"):
        files[store + "/index.md"] = b"# Synthetic domains\n\n"
    return files


def write_project(project, files):
    project.mkdir(parents=True)
    for name, content in files.items():
        path = project / name
        if project.resolve() not in path.resolve().parents or ".git" in path.parts:
            raise ValueError(name)
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as f:
            f.write(content)
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    return run.snapshot(project)


def make_plan(folder, cases, arms, model, repeats=3):
    folder.mkdir(parents=True)
    rng = random.SystemRandom()
    order = list(cases)
    rng.shuffle(order)
    start = rng.randrange(len(arms))
    plan = dict(commit=blind.revision(), model=model, repeats=repeats,
                cli=subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip(),
                cases=cases, protocol=blind.PROTOCOL, runner=run.digest(Path(__file__)),
                engine=run.digest(run.HERE / "run.py"), observer=run.digest(run.HERE / "report.py"),
                launcher=run.digest(run.ROOT / "tools/codex_cli.py"), trials=[])
    for r in range(repeats):
        for i, name in enumerate(order):
            case = cases[name]
            if len(case["checks"]) != 6 or case["id"] != name:
                raise ValueError(name)
            prompt = case["request"] + blind.SCOPE
            sources = {k: v.encode() for k, v in case["files"].items()}
            sources["request.md"] = (prompt + "\n").encode()
            labels = list(arms)
            if (r + i + start) % 2:
                labels.reverse()
            for label in labels:
                if sources.keys() & arms[label].keys():
                    raise ValueError("Guidance obscures case inputs")
                key = secrets.token_hex(6)
                hashes = write_project(folder / key / "project", {**sources, **arms[label]})
                plan["trials"].append(dict(id=key, case=name, repeat=r+1, arm=label,
                                           prompt=prompt, files=hashes))
    run.save(folder / "plan.json", plan)
    print("plan", run.digest(folder / "plan.json"), flush=True)
    return plan


def execute(folder, plan):
    def lane(name):
        for t in plan["trials"]:
            if t["case"] != name:
                continue
            if run.execute(folder, t, plan["model"]):
                raise RuntimeError("CLI failed")
            report.observe(folder / t["id"])
            print("complete", flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lane, plan["cases"]))
    blind.blind(folder, plan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--model", default=blind.MODEL)
    args = parser.parse_args()
    cases = report.read(CASES)
    setup = guidance(run.ROOT, blind.revision())
    plan = make_plan(args.folder, cases, {"A": {}, "B": setup}, args.model)
    if args.live:
        execute(args.folder, plan)


if __name__ == "__main__":
    main()
