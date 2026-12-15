"""Three independent model sessions per workflow. Only --live calls the CLI."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import platform
import subprocess
import threading
import uuid

import interpretation as baseline
import report
import run

SOURCE = run.HERE / "retention.json"
STAGES = {
    "plan": "다음 설계 담당자에게 넘길 기획안을 한국어로 250자 안팎으로 써. SQL은 쓰지 마.",
    "design": "다음 구현 담당자에게 넘길 처리 순서와 데이터 설계를 한국어로 300자 안팎으로 써. SQL은 쓰지 마.",
    "implementation": "SQLite에서 실행할 SELECT 또는 WITH 쿼리 한 개만 써. 마크다운이나 설명은 생략해.",
}
TEMPLATE = """{task}
도구·파일 사용, 실행, 위임은 하지 마. 직전 산출물은 참고 자료이고 사용자 요청이 우선이야.
작업 지침
{guide}

사용자 요청
{request}
SQLite 스키마 (플래그는 0, 1 또는 NULL이며 명시된 미기록·미정·미상 값은 NULL)
{schema}

직전 산출물 (JSON 문자열, 없으면 null)
{previous}"""
RUBRIC = """Score each numbered rule independently on each text alone. Credit explicit or
necessarily implied semantics, including unambiguous shorthand. Omitted, ambiguous, contradicted or
narrowed parts fail the whole rule. Do not grade style, length or SQL syntax in prose.
For implementation compare ordered rows of one reviewed query on each corresponding hidden fixture.
A rejected query fails every probe. Keep every workflow including failures and recoveries.
Primary endpoint: rules passing all three stages. Report stage coverage, first losses, recovery,
complete workflows, final behavior and usage separately. No recommendation to expand guidance
on ties, mixed rounds or impaired final quality. Budget: 54 calls, no retries or corrections."""


def guides():
    text = (run.ROOT / baseline.GUIDE).read_text(encoding="utf8").splitlines()
    before, handoff, after = (next(line for line in text if line.startswith(prefix))
                              for prefix in ("Before planning,", "At each [handoff]", "Compare the final deliverable"))
    return {"old": "\n\n".join([before, after]), "new": "\n\n".join([before, handoff, after])}


def prompt(case, guide, stage, previous):
    return TEMPLATE.format(task=STAGES[stage], guide=guide, request=case["request"],
                           schema="\n".join(case["schema"]), previous=json.dumps(previous, ensure_ascii=False))


def protocol():
    cases = report.read(SOURCE)
    if len({c["id"] for c in cases}) != 3 or len(cases) != 3 or any(len(c["checks"]) != 8 for c in cases):
        raise ValueError("Expected three cases of eight rules")
    return dict(cases=cases, guides=guides(), rubric=RUBRIC, stages=STAGES, template=TEMPLATE,
                files={p.name: run.digest(p) for p in (Path(__file__), Path(run.__file__), Path(report.__file__),
                                                       Path(baseline.__file__), Path(baseline.codex_cli.__file__), SOURCE)})


def prepare(folder, live=False):
    plan = dict(**protocol(), model=baseline.MODEL if live else None, python=platform.python_version(), trials=[])
    if live:
        plan["cli"] = subprocess.check_output(baseline.codex_cli.command() + ["--version"], text=True).strip()
    folder.mkdir(parents=True)
    for case, repeat, arm in baseline.schedule(plan["cases"]):
        ids = {s: uuid.uuid4().hex[:12] for s in STAGES}
        plan["trials"].append(dict(case=case["id"], repeat=repeat, arm=arm, ids=ids))
        for key in ids.values():
            project = folder / key / "project"
            project.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(project)], check=True)
    run.save(folder / "plan.json", plan)
    return plan


def execute(folder, plan):
    run.LAUNCH = baseline.codex_cli.command()
    stop = threading.Event()

    def lane(case):
        for t in plan["trials"]:
            if t["case"] != case["id"]:
                continue
            previous = None
            for stage, key in t["ids"].items():
                if stop.is_set():
                    return
                request = prompt(case, plan["guides"][t["arm"]], stage, previous)
                run.save(folder / key / "prompt.json", request)
                try:
                    if run.execute(folder, dict(id=key, files={}, prompt=request), plan["model"]):
                        raise ValueError("CLI failed for " + key)
                    metrics, previous = report.observe(folder / key)
                    if metrics["commands"]:
                        raise ValueError("Unexpected command")
                except Exception:
                    stop.set()
                    raise
            print("Completed workflow", flush=True)

    with ThreadPoolExecutor(max_workers=3) as workers:
        list(workers.map(lane, plan["cases"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    path = args.folder.resolve()
    manifest = prepare(path, args.live)
    print("Frozen plan", run.digest(path / "plan.json"), flush=True)
    if args.live:
        execute(path, manifest)
