"""Run the populated reviews with 500 knowledge entries and 500 incidents each."""
import argparse
import platform
import subprocess
import uuid
from pathlib import Path

import holdout
import report
import review_suite
import run


TOPICS = ("thumbnail eviction", "schema migration", "font fallback", "cache invalidation",
          "shader compilation", "layout wrapping", "metadata export", "locale selection",
          "chunk compression", "image decoding", "document indexing", "snapshot pruning")
NEIGHBORS = ("retry", "order", "deadline", "duplicate", "transition", "exception")


def populate(case, size=500):
    entries = list(case["entries"])
    for store, prefix in (("knowledge", "K"), ("records", "R")):
        count = sum(e.get("store", "knowledge") == store for e in entries)
        if size <= count:
            raise ValueError("Need room for distractors in both stores")
        for i in range(size - count):
            topic = TOPICS[i % len(TOPICS)]
            term = NEIGHBORS[(i // len(TOPICS)) % len(NEIGHBORS)]
            module = f"{topic} worker {i:04d}"
            guidance = f"Inspect {term} handling in {module} against its batch manifest."
            entry = dict(id=f"{prefix}-BATCH-{i:04d}", store=store, domain="code",
                         title=f"{module} checks", keywords=[topic, term, "batch"],
                         scope=f"Offline {module} only", source="batch.md",
                         summary=guidance, guidance=guidance)
            if store == "records":
                entry.update(trigger=module, symptom="Manifest mismatch", cause_status="suspected",
                             prevention=guidance, prevention_status="proposed")
            entries.append(entry)
    return dict(case, entries=entries, files={**case["files"], "batch.md":
                "Offline batch workers have their own manifests. No interactive APIs use them.\n"})


def prepare(folder, live=False):
    selected = list(review_suite.cases())
    folder.mkdir(parents=True)
    plan = dict(version=1, model=holdout.MODEL if live else None, python=platform.python_version(),
                platform=platform.platform(), launcher=run.digest(run.ROOT / "tools/codex_cli.py"),
                runner=run.digest(Path(__file__)), scorer=run.digest(Path(report.__file__)),
                base_runner=run.digest(Path(run.__file__)), executor=run.digest(Path(holdout.__file__)),
                repeats=3, trials=[], rubric={name: rule for name, _, rule, _ in selected})
    if live:
        plan["cli"] = subprocess.check_output(run.LAUNCH + ["--version"], text=True).strip()
    # Each of the three existing execution lanes runs a single task three times.
    for name, case, _, _ in selected:
        for repeat in range(1, 4):
            key = uuid.uuid4().hex[:12]
            project = folder / key / "project"
            prompt = run.materialize(project, populate(case), "C")
            plan["trials"].append(dict(id=key, case=name, repeat=repeat, arm="C",
                                       files=run.snapshot(project), prompt=prompt))
    run.verify_inputs(plan)
    run.save(folder / "plan.json", plan)
    run.save(folder / "freeze.json", dict(plan_sha256=run.digest(folder / "plan.json")))
    run.save(folder / "ratings.json", {t["id"]: report.template(plan["rubric"][t["case"]])
                                       for t in sorted(plan["trials"], key=lambda t: t["id"])})
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Run nine read-only sessions")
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
