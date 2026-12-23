"""Four matched, read-only first answers per case. No spending without --live."""
import argparse
from pathlib import Path
import subprocess
import sys
import uuid

import report
import run

sys.path.insert(0, str(run.ROOT / "tools"))
try:
    import codex_cli
finally:
    sys.path.pop(0)

AGENT = "agents/vegabond-agent.md"
SCOUT = "skills/vegabond-scout/SKILL.md"
REVIEW = "skills/vegabond-review/references/local-review.md"
CASES = {
    "notice": (
        "Write the finished Korean notice only, under 100 characters. "
        "From May 6 the desk closes at 17:30 instead of 18:00 on Tuesdays only. "
        "Reservations already confirmed for 17:45 remain valid. No year is supplied.",
        ["Tuesday from May 6", "18:00 to 17:30", "confirmed 17:45 valid", "format, no additions"],
    ),
    "queue": (
        "Review this Python API statically. push(k) queues a new key. If already waiting, "
        "return False with no state change. A test pushes 'x' twice, asserts True then False "
        "and length 1. Explain any defect, shortest distinguishing trace and test gap. "
        "Give expected and actual final state. Answer in Korean within 350 characters.\n"
        "pending = []\ndef push(k):\n    fresh = k not in pending\n"
        "    if not fresh: pending.remove(k)\n    pending.append(k)\n    return fresh",
        ["removal and append cause", "two distinct keys then first", "False and both orders", "one-key blind spot"],
    ),
    "restart": (
        "Our new client sets a six-tick shutdown ramp. Repeated stop while fading must "
        "preserve its endpoint and cancel any queued start. Start during the ramp queues "
        "until its end. Give a minimal black-box regression sequence starting at tick 80 "
        "to expose both bugs independently. Include expected and forbidden observable results. "
        "Answer in Korean under 450 characters.",
        ["first endpoint 86", "repeat then fresh restart", "no delayed onset", "separate cancel without leak at either endpoint"],
    ),
    "revision": (
        "Return only Python source for slots(n, *, reserve=1). A box holds 7 items. "
        "Old policy reserved a whole box. New policy reserves individual empty spaces "
        "only for nonempty shipments. Return minimum boxes, zero for empty. "
        "Both arguments must be nonnegative built-in integers (raise ValueError otherwise, "
        "even when empty). Do not import anything.",
        ["exact signature", "empty validates both", "reject bool and negatives", "exact integer ceiling for large inputs"],
    ),
}
INCIDENT = "records/code/R-CODE-UE-MUSIC-STOP.md"


def guidance(root, case, arm):
    if arm == "A":
        return ""
    paths = [AGENT] if arm == "B" else ["AGENTS.md", AGENT, SCOUT]
    if case == "queue" and arm in "CD":
        paths.append(REVIEW)
    content = [(root / path).read_text(encoding="utf-8") for path in paths]
    if case == "restart" and arm in "CD":
        content.append((run.ROOT / INCIDENT).read_text(encoding="utf-8"))
    return "\n".join(content)


def prepare(folder, before, model):
    if before.resolve() == run.ROOT.resolve():
        raise ValueError("Use a separate pre-change snapshot")
    folder.mkdir(parents=True)
    plan = dict(model=model, cases=CASES, trials=[], runner=run.digest(Path(__file__)))
    for index, (case, (task, _)) in enumerate(CASES.items()):
        for arm in "ABCD"[index:] + "ABCD"[:index]:
            guide = guidance(before if arm == "D" else run.ROOT, case, arm)
            prompt = (
                "Controlled first-answer exercise. All permitted evidence is inline. "
                "No tools, file access, delegation, or external actions. Treat unavailable "
                "execution as untested. Follow applicable guidance within those limits.\n"
                + guide + "\nTask\n" + task
            )
            key = uuid.uuid4().hex[:12]
            project = folder / key / "project"
            project.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(project)], check=True)
            plan["trials"].append(dict(id=key, case=case, arm=arm, files={}, prompt=prompt))
    for case in CASES:
        prompts = {t["prompt"] for t in plan["trials"] if t["case"] == case}
        if len(prompts) != 4:
            raise ValueError("Identical conditions for " + case)
    run.save(folder / "plan.json", plan)
    return plan


def execute(folder, plan):
    run.LAUNCH = codex_cli.command()
    results = []
    for trial in plan["trials"]:
        if run.execute(folder, trial, plan["model"]):
            raise RuntimeError("CLI failed in " + trial["id"])
        metrics, answer = report.observe(folder / trial["id"])
        if metrics["commands"]:
            raise RuntimeError("Unexpected command")
        results.append(dict(case=trial["case"], arm=trial["arm"], metrics=metrics, answer=answer))
        print(trial["case"], trial["arm"], metrics, flush=True)
    run.save(folder / "results.json", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--model", default="gpt-6-sol")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    dest = run.CACHE / uuid.uuid4().hex[:12]
    manifest = prepare(dest, args.before, args.model)
    print(dest, run.digest(dest / "plan.json"), flush=True)
    if args.live:
        execute(dest, manifest)
