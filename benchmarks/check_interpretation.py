"""Blind the answers, validate ratings and summarize the frozen paired trial."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from statistics import mean, median

import interpretation as bench
import report
import run


def validate(folder, pin, followup=None):
    if run.digest(folder / "plan.json") != pin:
        raise ValueError("Plan digest mismatch")
    plan = report.read(folder / "plan.json")
    source, rules = bench.inputs(plan.get("scope", False))
    cases = report.read(source)
    # The first published run predates --scope. Its pinned plan binds the exact runner and prompts.
    archived = pin == "59522b0bb86d9ecfdb20f0eecc539a34d23d5f384ab781e3f0e54dd35a48e508"
    if archived:
        rules = report.read(bench.BASELINE)["guides"]
    elif pin == "c57c4f9071476f9c3ad391ac0de972e43cdfdf5fd889f31b1a64fe6cccd6e887":
        rules = report.read(run.HERE / "results/2026-12-15-interpretation-scope.json")["guides"]
    schedule = list(bench.schedule(cases))
    if plan.get("followup") != followup:
        raise ValueError("Mismatched follow-up runner")
    if followup:
        if not plan.get("scope"):
            raise ValueError("Expected scope cases")
        rules = {"new": rules["new"]}
        schedule = [s for s in schedule if s[2] == "new"]
    if (plan["cases"] != cases or plan["source"] != run.digest(source)
            or plan["guides"] != rules or plan["model"] != bench.MODEL or plan["rubric"] != bench.RUBRIC
            or not plan.get("cli")):
        raise ValueError("Stale inputs or non-live plan")
    for module in (bench, run, report, bench.codex_cli):
        path = Path(module.__file__)
        if archived and module is bench:
            continue
        if plan["files"].get(path.name) != run.digest(path):
            raise ValueError("Changed runner dependency " + path.name)
    trials = plan["trials"]
    if len(cases) != 6 or len(trials) != len(schedule) or len({t["id"] for t in trials}) != len(schedule):
        raise ValueError("Missing or duplicate trial")
    for trial, (case, repeat, arm) in zip(trials, schedule):
        prompt = bench.INSTRUCTION.format(guide=rules[arm], request=case["request"])
        if (not re.fullmatch("[0-9a-f]{12}", trial["id"])
                or (trial["case"], trial["repeat"], trial["arm"]) != (case["id"], repeat, arm)
                or trial["prompt"] != prompt or trial["files"]):
            raise ValueError("Unmatched treatment or request")
    return plan


def collect(folder, plan):
    seen, rows = set(), []
    for t in plan["trials"]:
        directory = folder / t["id"]
        metrics, answer = report.observe(directory)
        events = [json.loads(line) for line in (directory / "events.jsonl").read_text(encoding="utf-8-sig").splitlines()]
        sessions = [e["thread_id"] for e in events if e["type"] == "thread.started"]
        if len(sessions) != 1 or not sessions[0] or sessions[0] in seen:
            raise ValueError("Expected distinct sessions")
        seen.add(sessions[0])
        if (metrics["commands"] or run.snapshot(directory / "project")
                or any(e["type"] == "item.completed" and e["item"]["type"] not in ("agent_message", "reasoning")
                       for e in events)):
            raise ValueError("Unexpected tools or files")
        rows.append(dict(id=t["id"], case=t["case"], repeat=t["repeat"], arm=t["arm"],
                         metrics=metrics, answer=answer, events=run.digest(directory / "events.jsonl"),
                         receipt=run.digest(directory / "execution.json")))
    return rows


def blind(rows):
    return {r["id"]: dict(case=r["case"], answer=r["answer"], fingerprint=report.fingerprint(r["answer"]))
            for r in sorted(rows, key=lambda x: (x["case"], x["id"]))}


def grade(case, row, rating):
    if rating.get("fingerprint") != report.fingerprint(row["answer"]):
        raise ValueError("Rating for different answer")
    missed = rating["missed"]
    extra = rating["extra"]
    needless = rating["needless"]
    asked = rating["asked"]
    if (not isinstance(missed, list) or any(type(n) is not int or n < 1 or n > len(case["required"]) for n in missed)
            or len(set(missed)) != len(missed) or type(asked) is not bool or (asked and not case["ask"])
            or not all(isinstance(a, list) and all(isinstance(v, str) and v.strip() for v in a)
                       for a in (extra, needless))):
        raise ValueError("Invalid rating")
    passed = not (missed or extra or needless) and asked == bool(case["ask"])
    if not passed and not rating.get("reason", "").strip():
        raise ValueError("Explain each failure")
    return dict(required=len(case["required"]), missed=missed, extra=extra, needless=needless,
                needs=bool(case["ask"]), asked=asked, passed=passed, reason=rating.get("reason", ""))


def summary(rows):
    def count(field):
        return sum(r["score"][field] for r in rows)

    def events(field):
        return sum(len(r["score"][field]) for r in rows)

    metrics = {key: round(mean(r["metrics"][key] for r in rows), 2)
               for key in ("input", "cached", "uncached", "output", "seconds")}
    metrics["total"] = round(mean(r["metrics"]["input"] + r["metrics"]["output"] for r in rows), 2)
    return dict(answers=len(rows), median_uncached=median(r["metrics"]["uncached"] for r in rows),
                unnecessary_question_answers=sum(bool(r["score"]["needless"]) for r in rows),
                content_passed=sum(not (r["score"]["missed"] or r["score"]["extra"]) for r in rows),
                passed=count("passed"), required=count("required"), missed=events("missed"),
                extra=events("extra"), needless=events("needless"), asked=count("asked"), needs=count("needs"),
                rounds=[sum(r["score"]["passed"] for r in rows if r["repeat"] == n) for n in (1, 2, 3)],
                mean=metrics)


def evaluate(rows, cases, ratings):
    if set(ratings) != {r["id"] for r in rows}:
        raise ValueError("Expected a rating for every answer")
    keys = {c["id"]: c for c in cases}
    pairs = {}
    for row in rows:
        row["score"] = grade(keys[row["case"]], row, ratings[row["id"]])
        pairs.setdefault((row["case"], row["repeat"]), {})[row["arm"]] = row["score"]["passed"]
    if len(pairs) != 18 or len(rows) != 36 or any(set(v) != set(bench.ARMS) for v in pairs.values()):
        raise ValueError("Incomplete pairs")
    comparison = Counter({k: 0 for k in ("gain", "loss", "both", "neither")})
    for pair in pairs.values():
        old, new = pair["old"], pair["new"]
        comparison["both" if old and new else "gain" if new else "loss" if old else "neither"] += 1
    return dict(summary={a: summary([r for r in rows if r["arm"] == a]) for a in bench.ARMS},
                pairs=dict(comparison), trials=rows)


def sensitivity(rows):
    """Post hoc diagnostics. Preserve the primary verdict for every answer."""
    result = {}
    for arm in bench.ARMS:
        group = [r for r in rows if r["arm"] == arm]
        result[arm] = dict(
            allow_notice_questions=sum(r["score"]["passed"] or
                                       (r["case"] == "notice" and not r["score"]["extra"]
                                        and not r["score"]["missed"] and not r["score"]["needs"])
                                       for r in group),
            allow_all_additions=sum(not (r["score"]["missed"] or r["score"]["needless"])
                                    and r["score"]["asked"] == r["score"]["needs"] for r in group))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pin", required=True)
    parser.add_argument("--ratings", type=Path)
    args = parser.parse_args()
    plan = validate(args.folder, args.pin)
    rows = collect(args.folder, plan)
    if not args.ratings:
        run.save(args.folder / "blind.json", blind(rows))
        return
    data = evaluate(rows, plan["cases"], report.read(args.ratings))
    if plan.get("scope"):
        data["scope"] = True
    else:
        data["sensitivity"] = sensitivity(rows)
    data.update(plan=args.pin, environment={k: plan[k] for k in ("cli", "model", "python")},
                guides=plan["guides"], source=plan["source"], rubric=plan["rubric"])
    run.save(args.folder / "interpretation-results.json", data)
    print(json.dumps(dict(summary=data["summary"], pairs=data["pairs"]), indent=2))


if __name__ == "__main__":
    main()
