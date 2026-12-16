"""Serial workspace revisions in disposable projects. No writes to the input checkout."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import secrets
import subprocess
import time

from field_trial import write_project
import report
import run

CASE = Path(__file__).with_name("field_project.json")
SCOPE = ("\nWork only inside this temporary Git project. Use Python standard library only. "
         "Do not access parent or sibling directories, read *.kr.md, use the network, "
         "change Git settings, modify harness instructions or delegate. "
         "Edit the actual files. Give a brief Korean handoff with checks and limitations.")


def files(project):
    return {k: v for k, v in run.snapshot(project).items()
            if "__pycache__" not in Path(k).parts}


def prepare(folder, arms, model, repeats=3):
    folder.mkdir(parents=True)
    case = report.read(CASE)
    plan = dict(model=model, source=run.digest(CASE), runner=run.digest(Path(__file__)),
                launcher=run.digest(run.ROOT / "tools/codex_cli.py"),
                cli=subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip(),
                prompts=[q + SCOPE for q in case["steps"]], trials=[])
    for i in range(repeats):
        for arm in (list(arms) if i % 2 == 0 else list(reversed(arms))):
            key = secrets.token_hex(6)
            src = {n: text.encode() for n, text in case["files"].items()}
            src.update(arms[arm])
            hashes = write_project(folder / key / "project", src)
            plan["trials"].append(dict(id=key, arm=arm, repeat=i+1, files=hashes))
    run.save(folder / "plan.json", plan)
    print("plan", run.digest(folder / "plan.json"), flush=True)
    return plan


def execute(folder, plan):
    original = set(report.read(CASE)["files"])
    def lane(pair):
        for trial in pair:
            trial_dir = folder / trial["id"]
            project = trial_dir / "project"
            before = trial["files"]
            for i, prompt in enumerate(plan["prompts"]):
                if files(project) != before:
                    raise ValueError("Input drift")
                step = trial_dir / str(i+1)
                step.mkdir()
                previous = "\nPrior request, already applied: " + plan["prompts"][0] if i else ""
                question = (previous + "\nCurrent request: " if i else "") + prompt
                args = run.LAUNCH + ["exec", "-m", plan["model"], "--ephemeral",
                        "--sandbox", "workspace-write", "-C", str(project), "--json",
                        "--output-last-message", str(step / "answer.txt"), "-"]
                start = time.monotonic()
                with (step/"events.jsonl").open("xb") as out, (step/"stderr.log").open("xb") as err:
                    status = subprocess.run(args, input=question.encode(), cwd=project,
                                            stdout=out, stderr=err, timeout=1200)
                elapsed = round(time.monotonic()-start, 3)
                if status.returncode:
                    raise RuntimeError("Failed project turn")
                after = files(project)
                if any(after.get(k) != v for k, v in trial["files"].items()
                       if k not in original):
                    raise ValueError("Protected guidance changed")
                for k in after:
                    if k in trial["files"] and k not in original:
                        continue
                    src = project / k
                    if project.resolve() not in src.resolve().parents:
                        raise ValueError("Output outside the project")
                    dst = step / "artifact" / k
                    dst.parent.mkdir(exist_ok=True, parents=True)
                    dst.write_bytes(src.read_bytes())
                run.save(step / "execution.json", dict(seconds=elapsed, before=before, after=after,
                         answer=run.digest(step/"answer.txt"), events=run.digest(step/"events.jsonl")))
                before = after
                print("stage", i+1, flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lane, [plan["trials"][i:i+2] for i in range(0, len(plan["trials"]), 2)]))
