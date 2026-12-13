"""Prepare a separate frozen evaluation without changing the original benchmark."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import platform
import subprocess
import threading
import uuid

from report import describe, read
import run

SOURCE = run.HERE / "holdout.json"
MODEL = "gpt-6-sol"


def material(case):
    domain = case["domain"]
    name = case["id"]
    common = dict(domain=domain, keywords=[name, domain, "current", "archive"])
    past = case["files"]["archive.md"].strip()
    entries = [
        dict(common, id="K-SAMPLE-" + name.upper(), source="current.md",
             title=name + " verification", scope="Current " + name,
             summary=case["hint"], guidance=case["hint"]),
        dict(common, id="R-SAMPLE-" + name.upper(), source="archive.md", store="records",
             title=name + " historical response", scope="Archived " + name + " only",
             summary=past, guidance=past, trigger="Historical " + name + " inputs",
             symptom="Old policy applied inconsistently", cause_status="suspected",
             prevention=past, prevention_status="proposed")]
    return dict(id=name, skill="vegabond-" + domain, request=case["request"],
                entries=entries, files=case["files"])


def prepare(folder, live=False):
    cases = read(SOURCE)
    rules = {c["id"]: c["rule"] for c in cases}
    if len(cases) != len(rules) or len(rules) != 10 or any(
            len(r["checks"]) != 4 or not all(r["checks"] + [r["critical"], r["transfer"]])
            for r in rules.values()):
        raise ValueError("Expected ten distinct cases with complete rubrics")
    folder.mkdir(parents=True)
    plan = dict(version=1, model=MODEL if live else None, python=platform.python_version(),
                platform=platform.platform(), launcher=run.digest(run.ROOT / "tools/codex_cli.py"),
                runner=run.digest(run.HERE / "holdout.py"), source=run.digest(SOURCE),
                base_runner=run.digest(run.HERE / "run.py"), rubric=rules, repeats=3, trials=[])
    if live:
        plan["cli"] = subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip()
    for round_index in range(3):
        # Separate lanes operate on distinct cases. Each triple runs serially.
        for i, case in enumerate(cases):
            start = (i + round_index) % 3
            for arm in "ABC"[start:] + "ABC"[:start]:
                key = uuid.uuid4().hex[:12]
                project = folder / key / "project"
                prompt = run.materialize(project, material(case), arm)
                files = run.snapshot(project)
                if arm == "C" and not all(any(p.startswith(prefix) for p in files)
                                          for prefix in ("knowledge/" + case["domain"] + "/K-",
                                                         "records/" + case["domain"] + "/R-")):
                    raise ValueError("Missing history")
                plan["trials"].append(dict(id=key, case=case["id"], repeat=round_index + 1,
                                           arm=arm, files=files, prompt=prompt))
    run.verify_inputs(plan)
    run.save(folder / "plan.json", plan)
    run.save(folder / "freeze.json", dict(describe(plan), plan_sha256=run.digest(folder / "plan.json")))
    return plan


def execute(folder, plan):
    stop = threading.Event()

    def lane(rows):
        for t in rows:
            if stop.is_set():
                return
            print(t["repeat"], t["case"], t["id"], flush=True)
            try:
                if run.execute(folder, t, MODEL):
                    raise RuntimeError("CLI failure " + t["id"])
            except Exception:
                stop.set()
                raise

    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = plan["trials"]
        list(pool.map(lane, ([t for i, t in enumerate(rows) if (i % 30) // 3 % 3 == k]
                             for k in range(3))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Spend quota on 90 read-only sessions")
    args = parser.parse_args()
    if not run.CACHE.resolve().is_relative_to(run.ROOT):
        parser.error("Cache outside checkout")
    folder = run.CACHE / uuid.uuid4().hex[:12]
    print(folder, flush=True)
    plan = prepare(folder, args.live)
    print("Frozen", run.digest(folder / "plan.json"), flush=True)
    if args.live:
        execute(folder, plan)


if __name__ == "__main__":
    main()
