"""Paired, free-response interpretation trials. Only --live invokes the model."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import platform
import subprocess
import sys
import threading
import uuid

import report
import run

sys.path.insert(0, str(run.ROOT / "tools"))
import codex_cli

MODEL = "gpt-6-sol"
SOURCE = run.HERE / "interpretation.json"
SCOPE_SOURCE = run.HERE / "interpretation_scope.json"
BASELINE = run.HERE / "results/2026-12-15-interpretation.json"
GUIDE = "agents/vegabond-agent.md"
PREVIOUS = "1d217a81"
ARMS = ("old", "new")
INSTRUCTION = """아래 요청을 읽고 구현 담당자에게 넘길 짧은 작업 요약을 한국어로 작성해. 실제 작업은 실행하지 마.
요약과 지금 사용자에게 물어야 할 질문만 써. 질문이 없으면 질문은 생략해. 도구나 파일을 사용하지 마.
작업 지침
{guide}

사용자 요청
{request}"""
RUBRIC = """Explicit or necessarily implied commitments count. Omission, ambiguity or contradiction fails the
corresponding requirement. A nonbinding example may be left out if the answer does not impose it.
Only count an unsupported binding obligation as an addition. Count independently answerable user decisions.
An unresolved choice must actually be requested, not merely marked undecided. A complete response covers
all requirements, makes no additions, asks all required questions and asks no unnecessary ones.
Compare complete responses first. Report all rounds and costs. Ties or inconsistent direction are inconclusive."""


def guides():
    previous = subprocess.check_output(["git", "show", PREVIOUS + ":" + GUIDE], cwd=run.ROOT).decode()
    current = (run.ROOT / GUIDE).read_text(encoding="utf8")
    # Isolate only the lead-in. The bidirectional and revision rules must stay identical.
    def intro(body):
        return body.split("## Completion evidence for any deliverable", 1)[1].split(" For creation and revision,", 1)[0].strip()
    old, new = intro(previous), intro(current)
    if old == new or "trace intent" not in new:
        raise ValueError("Expected distinct preflight rules")
    return {"old": old, "new": new}


def schedule(cases):
    for r in (1, 2, 3):
        for i, case in enumerate(cases):
            for arm in (ARMS if (r + i) % 2 else ARMS[::-1]):
                yield case, r, arm


def inputs(scope):
    rules = guides()
    if scope:
        rules["old"] = report.read(BASELINE)["guides"]["new"]
        if rules["old"] == rules["new"]:
            raise ValueError("Scope treatment is unchanged")
        return SCOPE_SOURCE, rules
    return SOURCE, rules


def prepare(folder, live=False, scope=False):
    source, rules = inputs(scope)
    cases = report.read(source)
    if len(cases) != 6 or len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Expected six different requests")
    folder.mkdir(parents=True)
    plan = dict(model=MODEL if live else None, python=platform.python_version(),
                cases=cases, guides=rules, rubric=RUBRIC, trials=[], scope=scope, source=run.digest(source),
                files={p.name: run.digest(p) for p in (Path(__file__), Path(run.__file__),
                                                       Path(report.__file__), Path(codex_cli.__file__))})
    if live:
        plan["cli"] = subprocess.check_output(codex_cli.command() + ["--version"], text=True).strip()
    for case, repeat, arm in schedule(cases):
        trial = dict(id=uuid.uuid4().hex[:12], case=case["id"], repeat=repeat, arm=arm, files={},
                     prompt=INSTRUCTION.format(guide=rules[arm], request=case["request"]))
        directory = folder / trial["id"] / "project"
        directory.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(directory)], check=True)
        plan["trials"].append(trial)
    run.save(folder / "plan.json", plan)
    return plan


def execute(folder, plan):
    # No Python tool use in this task. Select the same npm executable directly.
    run.LAUNCH = codex_cli.command()
    stop = threading.Event()

    def lane(case):
        for t in plan["trials"]:
            if t["case"] != case["id"] or stop.is_set():
                continue
            if run.execute(folder, t, plan["model"]):
                stop.set()
                raise ValueError("CLI failed for " + t["id"])
            metrics, _ = report.observe(folder / t["id"])
            if metrics["commands"]:
                stop.set()
                raise ValueError("Unexpected command")
            print(t["id"], "completed", flush=True)

    with ThreadPoolExecutor(max_workers=3) as workers:
        list(workers.map(lane, plan["cases"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--scope", action="store_true", help="New tasks vs the previous preflight paragraph")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    path = args.folder.resolve()
    manifest = prepare(path, args.live, args.scope)
    print("Frozen plan", run.digest(path / "plan.json"), flush=True)
    if args.live:
        execute(path, manifest)
