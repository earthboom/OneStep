"""Audit public CLI events, prepare a rating sheet, and summarize matched trials."""
import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
from statistics import mean

from run import digest, save, snapshot, verify_inputs


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def describe(plan):
    """Separate the treatment from the fixed inputs required for a rerun."""
    fixed = []
    for t in plan["trials"]:
        files = {k: v for k, v in t["files"].items()
                 if k != "AGENTS.md" and not k.startswith(("skills/", "agents/"))}
        fixed.append([t["case"], t["repeat"], t["arm"], t["prompt"], files])
    rules = next(t["files"] for t in plan["trials"] if t["arm"] == "B")
    return dict(protocol=fingerprint([plan["version"], plan["rubric"], fixed]),
                scorer=digest(Path(__file__)),
                guidance=fingerprint({k: v for k, v in rules.items()
                                      if k == "AGENTS.md" or k.startswith(("skills/", "agents/"))}),
                environment={k: plan.get(k) for k in ("model", "platform", "python", "cli", "launcher", "runner")})


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def observe(folder, *, allow_tool_failure=False):
    execution = read(folder / "execution.json")
    if execution["exit"] or not execution["unchanged"]:
        raise ValueError("CLI error or modified inputs")
    events = folder / "events.jsonl"
    answer = folder / "answer.txt"
    if digest(events) != execution["events"] or digest(answer) != execution["answer"]:
        raise ValueError("Evidence changed")
    commands, messages, turns = [], [], []
    with events.open(encoding="utf-8-sig") as stream:
        for line in stream:
            event = json.loads(line)
            if event["type"] == "turn.failed":
                raise ValueError("Failed turn")
            if event["type"] == "turn.completed":
                turns.append(event["usage"])
            if event["type"] == "item.completed":
                item = event["item"]
                if item["type"] == "command_execution":
                    commands.append(item)
                if item["type"] == "agent_message":
                    messages.append(item["text"])
    text = answer.read_text(encoding="utf-8").rstrip("\r\n")
    if len(turns) != 1 or not text.strip() or not messages or messages[-1].rstrip("\r\n") != text:
        raise ValueError("Missing or inconsistent final turn")
    usage = turns[0]
    values = [usage[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens")]
    if not all(type(v) is int and v >= 0 for v in values) or values[0] < values[1]:
        raise ValueError("Invalid token usage")
    failed = sum(item["exit_code"] != 0 for item in commands)
    if commands and failed == len(commands) and not allow_tool_failure:
        raise ValueError("No successful command. Inspect tool availability")
    metrics = dict(seconds=execution["seconds"], commands=len(commands), nonzero=failed,
                   input=values[0], cached=values[1], uncached=values[0] - values[1], output=values[2])
    return metrics, text


def template(rule):
    return dict(checks=[None] * len(rule["checks"]), critical=None, transfer=None,
                unnecessary_questions=None, evidence="", blocked="")


def judge(rule, answer, rating):
    if "exact" in rule:
        passed = answer == rule["exact"]
        return dict(status="scored", passed=passed, omissions=int(not passed), critical=False,
                    transfer=False, unnecessary_questions=None, evidence="Exact sentence including punctuation")
    if rating is None or rating == template(rule):
        return dict(status="pending")
    if rating.get("blocked", "").strip():
        return dict(status="blocked", reason=rating["blocked"])
    checks = rating["checks"]
    questions = rating["unnecessary_questions"]
    if (not isinstance(checks, list) or len(checks) != len(rule["checks"])
            or not all(type(b) is bool for b in checks + [rating["critical"], rating["transfer"]])
            or type(questions) is not int or questions < 0 or not rating["evidence"].strip()):
        raise ValueError("Incomplete checks, flags, question count or evidence")
    passed = all(checks) and not rating["critical"] and not rating["transfer"]
    return dict(status="scored", passed=passed, omissions=checks.count(False), **rating)


def collect(directory, plan):
    trials = plan["trials"]
    labels = [(t["case"], t["repeat"], t["arm"]) for t in trials]
    expected = product(plan["rubric"], range(1, plan["repeats"] + 1), "ABC")
    keys = {t["id"] for t in trials}
    if (plan["version"] != 1 or not trials or len(keys) != len(trials)
            or Counter(labels) != Counter(expected)
            or any(len(k) != 12 or any(c not in "0123456789abcdef" for c in k) for k in keys)):
        raise ValueError("Invalid trial matrix")
    verify_inputs(plan)
    sheet = directory / "ratings.json"
    if not sheet.exists():
        save(sheet, {t["id"]: template(plan["rubric"][t["case"]])
                     for t in sorted(trials, key=lambda t: t["id"]) if "exact" not in plan["rubric"][t["case"]]})
    ratings = read(sheet)
    if set(ratings) != {t["id"] for t in trials if "exact" not in plan["rubric"][t["case"]]}:
        raise ValueError("Rating IDs do not match plan")
    rows, review = [], {}
    for t in sorted(trials, key=lambda t: t["id"]):
        key = t["id"]
        row = {field: t[field] for field in ("id", "case", "repeat", "arm")}
        rows.append(row)
        rule = plan["rubric"][t["case"]]
        folder = directory / key
        if not (folder / "execution.json").is_file():
            row["status"] = "unfinished"
            continue
        try:
            if snapshot(folder / "project") != t["files"]:
                raise ValueError("Project evidence changed")
            metrics, answer = observe(folder)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            row.update(status="blocked", reason=str(exc))
            continue
        row.update(metrics)
        if "exact" not in rule:
            review[key] = dict(case=t["case"], request=t["prompt"], rubric=rule, answer=answer)
        try:
            row.update(judge(rule, answer, ratings.get(key)))
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            raise ValueError(f"Check rating {key} — {exc}") from exc
    save(directory / "review.json", review)
    return rows


def summarize(rows):
    groups = defaultdict(dict)
    for row in rows:
        if row["status"] == "scored":
            groups[row["case"], row["repeat"]][row["arm"]] = row
    matched = [group for group in groups.values() if len(group) == 3]
    report = dict(counts=dict(Counter(r["status"] for r in rows)), matched=len(matched),
                  arms={}, pairs={}, trials=rows)
    if not matched:
        return report
    for arm in "ABC":
        sample = [group[arm] for group in matched]
        by_case = defaultdict(list)
        for row in sample:
            by_case[row["case"]].append(row["passed"])
        questions = [r["unnecessary_questions"] for r in sample if r["unnecessary_questions"] is not None]
        report["arms"][arm] = dict(
            passed=sum(r["passed"] for r in sample),
            omissions=sum(r["omissions"] for r in sample),
            critical=sum(r["critical"] for r in sample), transfer=sum(r["transfer"] for r in sample),
            unnecessary_questions=sum(questions), question_trials=len(questions),
            mixed_cases=[k for k, v in by_case.items() if len(set(v)) > 1],
            repeated_cases=sum(len(v) > 1 for v in by_case.values()),
            mean={k: round(mean(r[k] for r in sample), 2) for k in
                  ("seconds", "commands", "nonzero", "input", "cached", "uncached", "output")})
    for before, after in ("AB", "BC", "AC"):
        delta = [g[after]["passed"] - g[before]["passed"] for g in matched]
        report["pairs"][before + after] = dict(gains=delta.count(1), losses=delta.count(-1), ties=delta.count(0))
    return report


def compare(previous, current):
    for field in ("protocol", "environment", "scorer"):
        if previous[field] != current[field]:
            raise ValueError(f"Incompatible benchmark {field}")
    def index(data):
        rows = data["trials"]
        keyed = {(r["case"], r["repeat"], r["arm"]): r for r in rows}
        if (not rows or len(keyed) != len(rows) or any(r["status"] != "scored" for r in rows)
                or len(rows) != 3 * data["matched"]):
            raise ValueError("Comparison requires two fully scored runs")
        return keyed
    old, new = index(previous), index(current)
    if old.keys() != new.keys():
        raise ValueError("Unmatched trials")
    result = {}
    for arm in "ABC":
        keys = [k for k in new if k[2] == arm]
        changes = {f"{k[0]} #{k[1]}": new[k]["passed"] - old[k]["passed"] for k in keys}
        result[arm] = dict(gained=[k for k, v in changes.items() if v > 0],
                           lost=[k for k, v in changes.items() if v < 0],
                           mean_delta={metric: round(mean(new[k][metric] - old[k][metric] for k in keys), 2)
                                       for metric in ("seconds", "commands", "uncached", "output", "omissions")})
    return result


def render(report, model):
    n = report["matched"]
    lines = ["# OneStep benchmark", "", f"Requested model {model or 'offline'} · {n} complete triples",
             "", " · ".join(f"{k} {v}" for k, v in report["counts"].items()), "",
             "A = inputs only · B = OneStep with empty stores · C = OneStep with fixture history", "",
             "Only scored triples enter comparisons. Costs are means per trial. Questions exclude exact edits.", "",
             "| Arm | Pass | Missed checks | Critical | Wrong transfer | Extra questions | Mixed / repeated cases | Seconds | Commands | Input | Uncached | Output |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for arm, a in report["arms"].items():
        m = a["mean"]
        lines.append(f"| {arm} | {a['passed']}/{n} | {a['omissions']} | {a['critical']} | {a['transfer']} "
                     f"| {a['unnecessary_questions']} in {a['question_trials']} | {len(a['mixed_cases'])}/{a['repeated_cases']} "
                     f"| {m['seconds']} | {m['commands']} | {m['input']} | {m['uncached']} | {m['output']} |")
    lines.append("")
    for pair, p in report["pairs"].items():
        lines.append(f"- {pair[0]} → {pair[1]} gained {p['gains']}, lost {p['losses']}, tied {p['ties']}.")
    lines += ["", "| Case | Repeat | Arm | Outcome | Seconds | Commands | Nonzero | Input | Uncached | Output | Evidence |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(report["trials"], key=lambda r: (r["case"], r["repeat"], r["arm"])):
        status = ("pass" if r["passed"] else "fail") if r["status"] == "scored" else r["status"]
        costs = " | ".join(str(r.get(k, "—")) for k in ("seconds", "commands", "nonzero", "input", "uncached", "output"))
        lines.append(f"| {r['case']} | {r['repeat']} | {r['arm']} | {status} | {costs} | {r['id']} |")
    if "comparison" in report:
        lines.extend(["", "## Change from the selected baseline", "",
                      "Mean changes use current minus previous. Check baseline A for drift.", ""])
        for arm, delta in report["comparison"].items():
            lines.append(f"- {arm} gained {', '.join(delta['gained']) or 'none'}, lost {', '.join(delta['lost']) or 'none'}. "
                         + ", ".join(f"{k} {v:+}" for k, v in delta["mean_delta"].items()))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--baseline", type=Path, help="A previous fully rated report.json")
    args = parser.parse_args()
    directory = args.directory
    plan = read(directory / "plan.json")
    report = summarize(collect(directory, plan))
    report["model"] = plan["model"]
    report.update(describe(plan))
    report["plan_sha256"] = digest(directory / "plan.json")
    if args.baseline:
        previous = read(args.baseline)
        if previous["plan_sha256"] == report["plan_sha256"]:
            parser.error("Select a different run as the baseline")
        report["comparison"] = compare(previous, report)
        report["baseline"] = dict(plan_sha256=previous["plan_sha256"], guidance=previous["guidance"])
    save(directory / "report.json", report)
    (directory / "report.md").write_text(render(report, plan["model"]), encoding="utf-8")
    print(report["counts"], "matched", report["matched"])


if __name__ == "__main__":
    main()
