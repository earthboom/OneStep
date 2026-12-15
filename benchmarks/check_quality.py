"""Review first answers locally, then score the complete frozen matrix."""
import argparse
import json
import math
from pathlib import Path
import re

import holdout
import quality
import quality_picker as picker
import report
import run


def verified_plan(folder):
    frozen = report.read(folder / "freeze.json")["plan_sha256"]
    if run.digest(folder / "plan.json") != frozen:
        raise ValueError("Plan digest changed")
    plan = report.read(folder / "plan.json")
    if (plan["model"], plan["repeats"], plan["lanes"], plan["version"]) != (
            quality.MODEL, quality.REPEATS, quality.LANES, 1):
        raise ValueError("Expected the live comparison")
    if any(not re.fullmatch("[0-9a-f]{12}", t["id"]) for t in plan["trials"]):
        raise ValueError("Invalid trial ID")
    sources = dict(launcher=run.ROOT / "tools/codex_cli.py", runner=Path(quality.__file__),
                   source=quality.SOURCE, base_runner=Path(run.__file__),
                   fixture=Path(holdout.__file__), scorer=Path(report.__file__))
    for field, path in sources.items():
        if plan[field] != run.digest(path):
            raise ValueError("Changed " + field)
    quality.validate(plan)
    return plan


def observations(folder, plan):
    for trial in sorted(plan["trials"], key=lambda t: t["id"]):
        sub = folder / trial["id"]
        if run.snapshot(sub / "project") != trial["files"]:
            raise ValueError("Input drift " + trial["id"])
        metrics, answer = report.observe(sub)
        if not math.isfinite(metrics["seconds"]) or metrics["seconds"] <= 0:
            raise ValueError("Invalid elapsed time")
        yield trial, answer, metrics


def review(folder, plan):
    sheet = {}
    for t, answer, _ in observations(folder, plan):
        key, name = t["id"], t["case"]
        print(key, name, len(answer), answer, sep="\n")
        if name == "picking":
            print("Python SHA-256", picker.code_hash(picker.extract(answer)[0]))
        if name == "shelf":
            print("Inspect commands and results in", key + "/events.jsonl")
        sheet[key] = report.template(plan["rubric"][name])
    if not (folder / "ratings.json").exists():
        run.save(folder / "ratings.json", sheet)


def activity(path):
    ownership = 0
    tool_references = 0
    with path.open(encoding="utf-8-sig") as stream:
        for event in map(json.loads, stream):
            if event["type"] != "item.completed":
                continue
            item = event["item"]
            if item["type"] != "command_execution":
                continue
            output = item.get("aggregated_output") or ""
            if item["exit_code"] and "detected dubious ownership" in output:
                ownership += 1
            command = item["command"].replace("\\", "/").lower()
            if re.search(r"\btools/[^/\s]+\.py\b", command):
                tool_references += 1
    return dict(ownership_errors=ownership, tools_py_mentions=tool_references)


def grade(folder, plan, approvals):
    ratings = report.read(folder / "ratings.json")
    if set(ratings) != {t["id"] for t in plan["trials"]}:
        raise ValueError("Ratings must match the full matrix")
    if set(approvals) != {t["id"] for t in plan["trials"] if t["case"] == "picking"}:
        raise ValueError("Supply separate code approvals for every picking trial")
    rows = []
    for t, answer, metrics in observations(folder, plan):
        key = t["id"]
        result = report.judge(plan["rubric"][t["case"]], answer, ratings[key])
        if result["status"] != "scored":
            raise ValueError("Incomplete review " + key)
        row = {field: t[field] for field in ("id", "case", "repeat", "arm")}
        if key in approvals:
            checks, row["tests"] = picker.run_reviewed(answer, approvals[key])
            if checks != result["checks"]:
                raise ValueError("Reconcile execution with review " + key)
        row.update(activity(folder / key / "events.jsonl"))
        rows.append(dict(row, **metrics, **result, characters=len(answer),
                         execution=run.digest(folder / key / "execution.json")))
    summary = report.summarize(rows)
    summary.update(report.describe(plan))
    summary.update(plan_sha256=run.digest(folder / "plan.json"), source=plan["source"],
                   evaluator=run.digest(Path(__file__)), picker=run.digest(Path(picker.__file__)),
                   tools=report.fingerprint(plan["tools"]), lanes=plan["lanes"])
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--review", action="store_true")
    modes.add_argument("--approved-code", type=Path,
                       help="Trusted, manually approved mapping from ID to SHA-256. Executes those functions.")
    args = parser.parse_args()
    plan = verified_plan(args.folder)
    if args.review:
        review(args.folder, plan)
    else:
        result = grade(args.folder, plan, report.read(args.approved_code))
        run.save(args.folder / "quality-result.json", result)
        print(json.dumps(result["arms"], indent=2))
