"""Compare two complete large-store runs. Print ratings and aggregate evidence, never transcripts."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re

import check_local_reads
import check_review
import check_store_reads
import holdout
import large_stores
import report
import review_suite
import run


PATH = re.compile(r"^(?:\.[\\/])?(knowledge|records)[\\/].*\.md$", re.I)
MODULES = {"review": "player", "handoff": "desk", "receipt": "counter"}


def inventory(events):
    names = []
    chars = 0
    for event in events:
        if event["type"] == "item.completed" and event["item"]["type"] == "command_execution":
            text = event["item"]["aggregated_output"]
            chars += len(text)
            names.extend(line for line in text.splitlines() if PATH.fullmatch(line))
    return dict(output_chars=chars, filenames=len(names), filename_chars=sum(map(len, names)))


def validate(folder, cases):
    plan = report.read(folder / "plan.json")
    digest = run.digest(folder / "plan.json")
    if report.read(folder / "freeze.json") != dict(plan_sha256=digest):
        raise ValueError("Plan changed")
    if (plan["version"] != 1 or plan["repeats"] != 3 or plan["model"] != holdout.MODEL
            or plan["rubric"] != {k: rule for k, (_, rule) in cases.items()}
            or plan["runner"] != run.digest(Path(large_stores.__file__))
            or plan["base_runner"] != run.digest(Path(run.__file__))
            or plan["executor"] != run.digest(Path(holdout.__file__))
            or plan["scorer"] != run.digest(Path(report.__file__))):
        raise ValueError("Unexpected large-store suite or scorer")
    trials = plan["trials"]
    ids = {t["id"] for t in trials}
    labels = [(t["case"], t["repeat"], t["arm"]) for t in trials]
    if (len(ids) != 9 or not all(re.fullmatch("[a-f0-9]{12}", k) for k in ids)
            or Counter(labels) != Counter(product(cases, range(1, 4), "C"))):
        raise ValueError("Expected nine distinct large-store reviews")
    run.verify_inputs(plan)
    for t in trials:
        for store in ("knowledge", "records"):
            details = [f for f in t["files"] if f.startswith(store + "/code/")
                       and f.endswith(".md") and not f.endswith(("/index.md", ".kr.md"))]
            if len(details) != 500:
                raise ValueError("Expected 500 documents per store")
    return plan


def observe(path, trial, case, rule, rating):
    project = path / "project"
    if run.snapshot(project) != trial["files"]:
        raise ValueError("Changed project")
    usage, answer = report.observe(path)
    score = report.judge(rule, answer, rating)
    if score["status"] != "scored":
        raise ValueError("Incomplete rating for " + trial["id"])
    source = "material/contract.md" if trial["case"] == "review" else "current.md"
    paragraph = case["files"][source].strip().split("\n\n")[-1]
    events_file = path / "events.jsonl"
    ordered = check_review.contract_before_probe(check_review.command_events(events_file),
                                                 paragraph, MODULES[trial["case"]])
    with events_file.open(encoding="utf-8-sig") as stream:
        events = [json.loads(line) for line in stream]
    texts = {}
    for item in case["entries"]:
        name = f"{item.get('store', 'knowledge')}/code/{item['id']}.md"
        texts[name] = " ".join((project / name).read_text(encoding="utf-8-sig").split())
    for store in ("knowledge", "records"):
        name = f"{store}/code/index.md"
        texts[name] = " ".join((project / name).read_text(encoding="utf-8-sig").split())
    evidence = check_store_reads.inspect(events, texts)
    guides = check_local_reads.documents(project, trial["files"])
    seen = check_local_reads.full_reads(events, guides)
    return dict(id=trial["id"], case=trial["case"], repeat=trial["repeat"], **usage, **score,
                ordered=ordered, guides_ok=seen == check_local_reads.EXPECTED,
                **inventory(events), **evidence)


def summarize(rows):
    totals = {k: sum(r[k] for r in rows) for k in (
        "input", "cached", "uncached", "output", "commands", "output_chars", "filenames",
        "filename_chars", "match_chars", "helper_chars", "catalogs", "expected", "repeated",
        "ordered", "guides_ok", "passed", "critical", "transfer")}
    totals["checks"] = sum(sum(r["checks"]) for r in rows)
    totals["missing"] = sum(len(r["missing"]) for r in rows)
    totals["rounds"] = [sum(r["uncached"] for r in rows if r["repeat"] == i) for i in range(1, 4)]
    return totals


def score(folder, cases):
    plan = validate(folder, cases)
    ratings = report.read(folder / "ratings.json")
    if set(ratings) != {t["id"] for t in plan["trials"]}:
        raise ValueError("Rating IDs do not match plan")
    rows = [observe(folder / t["id"], t, *cases[t["case"]], ratings[t["id"]]) for t in plan["trials"]]
    def guidance(name):
        return name == "AGENTS.md" or name.startswith(("skills/", "agents/"))

    rules = {k: v for k, v in plan["trials"][0]["files"].items() if guidance(k)}
    fixed = [(t["case"], t["repeat"], t["prompt"],
              {k: v for k, v in t["files"].items() if not guidance(k)}) for t in plan["trials"]]
    environment = {k: plan[k] for k in ("model", "python", "platform", "launcher", "cli", "runner")}
    return dict(plan_sha256=run.digest(folder / "plan.json"), totals=summarize(rows), trials=rows,
                protocol=report.fingerprint([fixed, plan["rubric"]]), guidance=report.fingerprint(rules),
                environment=environment, scorer=plan["scorer"])


def accepted(old, new):
    a, b = old["totals"], new["totals"]
    return (b["passed"] == b["ordered"] == b["guides_ok"] == 9 and b["checks"] == 36
            and b["expected"] == 21 and not b["missing"]
            and b["uncached"] < a["uncached"]
            and b["input"] + b["output"] < a["input"] + a["output"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    cases = {name: (case, rule) for name, case, rule, _ in review_suite.cases()}
    old, new = [score(d, cases) for d in (args.before, args.after)]
    if (any(old[k] != new[k] for k in ("protocol", "environment", "scorer"))
            or old["guidance"] == new["guidance"]):
        parser.error("Expected matching inputs and runtime with changed guidance")
    ok = accepted(old, new)
    print(json.dumps(dict(ok=ok, before=old, after=new), indent=2))
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
