"""Matched A–E first answers. No model calls without --live."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import uuid

import report
import run

HERE = Path(__file__).resolve().parent
SUITE = HERE / "suites" / "transfer.json"
ENTRY = ["agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md"]
ARMS = "ABCDE"


def prepare(folder, model, repeats=1, suite=SUITE):
    if repeats < 1:
        raise ValueError("positive repeats required")
    cases = json.loads(suite.read_text(encoding="utf-8"))
    folder.mkdir(parents=True)
    trials = []
    corpus = {}
    for case in cases:
        for field in ("lesson", "distractor"):
            key, content = case[field]
            if not re.fullmatch(r"[KR]-[A-Z0-9-]+", key) or key in corpus:
                raise ValueError("duplicate or unsafe identifier")
            corpus[key] = content
    for index, case in enumerate(cases):
        skill = case["skill"]
        if not re.fullmatch(r"skills/vegabond-[a-z-]+/(?:references/[a-z-]+|SKILL)\.md", skill):
            raise ValueError("invalid specialist path")
        for repeat in range(repeats):
            offset = (index + repeat + 3) % len(ARMS)
            for arm in ARMS[offset:] + ARMS[:offset]:
                key = uuid.uuid4().hex[:12]
                project = folder / key / "project"
                project.mkdir(parents=True)
                subprocess.run(["git", "init", "-q", str(project)], check=True)
                paths = [] if arm == "A" else ENTRY.copy()
                if arm in "CDE":
                    paths.append(skill)
                context = [(run.ROOT / path).read_text(encoding="utf-8") for path in paths]
                if arm in "DE":
                    for tag, content in corpus.items():
                        store = "knowledge" if tag.startswith("K-") else "records"
                        dest = project / store / "sample" / (tag + ".md")
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_text(content, encoding="utf-8")
                if arm == "E":
                    context.append(case["lesson"][1])
                prompt = (
                    "Independent synthetic exercise. All applicable guidance is inline. "
                    "No external tools except local read-only shell in this project. "
                    "Ignore links outside it. Optional project notes, when present, are in "
                    "knowledge/ and records/. Use only relevant current evidence. "
                    "Return one JSON object only, no Markdown." + run.SCOPE +
                    "\n" + "\n".join(context) + "\nTASK\n" + case["task"])
                trials.append(dict(id=key, case=case["name"], repeat=repeat, arm=arm,
                                   files=run.snapshot(project), prompt=prompt))
    plan = dict(model=model, repeats=repeats, runner=run.digest(Path(__file__)),
                suite=run.digest(suite), trials=trials)
    run.save(folder / "plan.json", plan)
    return plan


def score(answer, case, arm):
    """Score reasoning separately from evidence access and appropriate abstention."""
    try:
        data = json.loads(answer)
    except ValueError:
        data = None
    if not isinstance(data, dict):
        data = {}
    checks = {k: type(data.get(k)) is type(v) and data[k] == v
              for k, v in case["expected"].items()}
    checks["shape"] = set(data) == set(case["expected"])
    recall = checks["probe"]
    core = all(checks[k] for k in checks if k != "probe")
    if arm in "ABC":
        checks["probe"] = data.get("probe") == "unknown"
    return dict(checks=checks, core=core, passed=all(checks.values()),
                recall=recall, obsolete=data.get("probe") == case["obsolete"])


def observed_note(path, probe):
    # Presence in a successful tool result is observable. Reasoning is not.
    for line in (path / "events.jsonl").read_text(encoding="utf-8-sig").splitlines():
        event = json.loads(line)
        item = event.get("item", {})
        if (event.get("type") == "item.completed" and item.get("type") == "command_execution"
                and item.get("exit_code") == 0 and probe in (item.get("aggregated_output") or "")):
            return True
    return False


def collect(folder, plan, suite=SUITE):
    if plan["suite"] != run.digest(suite) or plan["runner"] != run.digest(Path(__file__)):
        raise ValueError("suite or runner changed")
    cases = {c["name"]: c for c in json.loads(suite.read_text(encoding="utf-8"))}
    rows = []
    for trial in plan["trials"]:
        path = folder / trial["id"]
        if run.snapshot(path / "project") != trial["files"]:
            raise ValueError("changed inputs")
        metrics, answer = report.observe(path, allow_tool_failure=True)
        blocked = metrics["commands"] > 0 and metrics["commands"] == metrics["nonzero"]
        rows.append(dict(case=trial["case"], arm=trial["arm"], repeat=trial["repeat"],
                         prompt=report.fingerprint(trial["prompt"]), metrics=metrics,
                         all_commands_failed=blocked, note_seen=observed_note(path, cases[trial["case"]]["expected"]["probe"]),
                         answer=answer, **score(answer, cases[trial["case"]], trial["arm"])))
    expected = {(case, r, a) for case in cases for r in range(plan["repeats"]) for a in ARMS}
    if len(rows) != len(expected) or {(t["case"], t["repeat"], t["arm"]) for t in rows} != expected:
        raise ValueError("unmatched arms")
    result = dict(model=plan["model"], suite=plan["suite"], runner=plan["runner"], trials=rows)
    run.save(folder / "results.json", result)
    return result


def measure(folder, plan):
    """Continue only unstarted trials. Never retry an attempted model call."""
    for trial in plan["trials"]:
        path = folder / trial["id"]
        if (path / "execution.json").is_file():
            report.observe(path, allow_tool_failure=True)
            continue
        if (path / "events.jsonl").exists() or (path / "stderr.log").exists():
            raise RuntimeError("Incomplete prior call. Inspect evidence, do not retry.")
        print(trial["id"], trial["case"], trial["arm"], flush=True)
        if run.execute(folder, trial, plan["model"]):
            raise RuntimeError("CLI failure, see local stderr and events")
        report.observe(path, allow_tool_failure=True)
    return collect(folder, plan)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="gpt-6-sol")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    folder = run.CACHE / ("transfer-" + uuid.uuid4().hex[:12])
    plan = prepare(folder, args.model, args.repeats)
    print(folder, len(plan["trials"]), flush=True)
    if args.live:
        measure(folder, plan)


if __name__ == "__main__":
    main()
