"""Matched first answers. Rating IDs are independent of execution order and trial IDs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import io
import platform
import random
import re
import secrets
import subprocess
import zipfile
from pathlib import Path

import report
import run

CASES = run.HERE / "practical_blind.json"
MODEL = "gpt-6-sol"
PROTOCOL = {
    "score": "Six binary checks per answer, equal task weights. One means met.",
    "repair": ["ready", "local edits", "substantial revision", "replace"],
    "decision": "Compare quality first. Inspect per-task losses, repair needs, token and time costs. No extrapolation from one pair per task.",
    "judge": "One blinded AI reader. Review submitted code before isolated probes. No cost data or arm mapping until scores are locked.",
}
SCOPE = ("\nDeliver only the requested artifact. Do not add process notes, citations to project "
         "paths or a verification status." + run.SCOPE)


def revision():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=run.ROOT, text=True).strip()


def guidance(commit):
    # Pin the treatment to tracked sources, even in a working tree with unrelated edits.
    raw = subprocess.check_output(["git", "archive", "--format=zip", commit, "--",
                                   "AGENTS.md", "agents", "skills", ":(exclude)*.kr.md",
                                   ":(exclude)skills/*/tests/**"], cwd=run.ROOT)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        return {n: z.read(n) for n in z.namelist()
                if not n.endswith(("/", ".kr.md")) and "tests" not in Path(n).parts}


def prepare(folder, live=False, model=MODEL):
    cases = report.read(CASES)
    if len(cases) != 7 or len({c["id"] for c in cases}) != 7 or any(
            len(c["checks"]) != 6 or not all(c["checks"]) for c in cases):
        raise ValueError("Expected seven distinct cases with six checks each")
    folder.mkdir(parents=True)
    commit = revision()
    guides = guidance(commit)
    rng = random.SystemRandom()
    rng.shuffle(cases)
    plan = dict(commit=commit, model=model if live else None, protocol=PROTOCOL,
                python=platform.python_version(), source=run.digest(CASES),
                runner=run.digest(Path(__file__)), base=run.digest(run.HERE / "run.py"),
                observer=run.digest(run.HERE / "report.py"),
                launcher=run.digest(run.ROOT / "tools/codex_cli.py"), trials=[])
    if live:
        plan["cli"] = subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip()
    first = rng.randrange(2)
    for i, c in enumerate(cases):
        for arm in ("AB" if (i + first) % 2 else "BA"):
            key = secrets.token_hex(6)
            project = folder / key / "project"
            project.mkdir(parents=True)
            prompt = c["request"] + SCOPE
            for name, data in {**c["files"], "request.md": prompt + "\n"}.items():
                if Path(name).name != name:
                    raise ValueError("Only top-level task files")
                (project / name).write_bytes(data.encode())
            if arm == "B":
                for name, data in guides.items():
                    target = project / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data)
                for store in ("knowledge", "records"):
                    (project / store).mkdir()
                    (project / store / "index.md").write_bytes(b"# Synthetic domains\n\n")
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            plan["trials"].append(dict(id=key, arm=arm, case=c["id"], prompt=prompt,
                                       files=run.snapshot(project)))
    validate(plan)
    run.save(folder / "plan.json", plan)
    return plan


def validate(plan):
    run.verify_inputs(plan)
    cases = {c["id"]: c for c in report.read(CASES)}
    rows = plan["trials"]
    if (len(rows) != 2 * len(cases) or len({t["id"] for t in rows}) != len(rows)
            or {(t["case"], t["arm"]) for t in rows} != {(c, a) for c in cases for a in "AB"}
            or any(t["prompt"] != cases[t["case"]]["request"] + SCOPE for t in rows)
            or any(not re.fullmatch("[0-9a-f]{12}", t["id"]) for t in rows)):
        raise ValueError("Incomplete or unmatched experiment")


def execute(folder, plan):
    def lane(pairs):
        for pair in pairs:
            for t in pair:
                if run.execute(folder, t, plan["model"]):
                    raise RuntimeError("CLI failure. Inspect private logs before a fresh experiment.")
                report.observe(folder / t["id"])
            print("Pair complete", flush=True)
    pairs = [plan["trials"][i:i+2] for i in range(0, len(plan["trials"]), 2)]
    # Counterbalance which lane receives the first arm. No pair runs concurrently.
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lane, ([pairs[i] for i in (0, 3, 4, 6)],
                             [pairs[i] for i in (1, 2, 5)])))


def blind(folder, plan):
    rows = []
    for t in plan["trials"]:
        path = folder / t["id"]
        if run.snapshot(path / "project") != t["files"]:
            raise ValueError("Fixture drift")
        _, answer = report.observe(path)
        if t["id"] in answer or re.search(r"(?i)onestep|vegabond|AGENTS\.md|[a-z]:[\\/]", answer):
            raise ValueError("Potential identity leak. Inspect privately before grading.")
        rows.append((t["id"], dict(case=t["case"], answer=answer)))
    random.SystemRandom().shuffle(rows)
    key, sheet = {}, {}
    for trial, item in rows:
        label = secrets.token_hex(5)
        key[label] = trial
        sheet[label] = item
    if len(sheet) != len(rows) or (folder / "key.json").exists():
        raise ValueError("Duplicate or previously assigned labels")
    run.save(folder / "key.json", key)
    run.save(folder / "blind.json", sheet)
    print("Blind packet", run.digest(folder / "blind.json"), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--model", default=MODEL)
    args = parser.parse_args()
    folder = run.CACHE / ("practical-" + secrets.token_hex(6))
    plan = prepare(folder, args.live, args.model)
    print(folder, run.digest(folder / "plan.json"), flush=True)
    if args.live:
        execute(folder, plan)
        blind(folder, plan)


if __name__ == "__main__":
    main()
