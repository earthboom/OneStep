"""Compare cumulative CLI input and observable command overlap across scored runs."""
import argparse
import json
from pathlib import Path

import report


def command_groups(events):
    """A group starts when a command begins with no other command in flight."""
    active, seen = set(), set()
    groups = chars = 0
    for event in events:
        item = event.get("item", {})
        if item.get("type") != "command_execution":
            continue
        key = item["id"]
        if event["type"] == "item.started":
            if key in seen:
                raise ValueError("Repeated command start")
            if not active:
                groups += 1
            active.add(key)
            seen.add(key)
        elif event["type"] == "item.completed":
            if key not in active:
                raise ValueError("Unmatched command completion")
            active.remove(key)
            chars += len(item["aggregated_output"])
    if active:
        raise ValueError("Incomplete command trace")
    return dict(groups=groups, commands=len(seen), output_chars=chars)


def profile(folder, data):
    plan = report.read(folder / "plan.json")
    frozen = dict(report.describe(plan), plan_sha256=report.digest(folder / "plan.json"))
    if frozen != report.read(folder / "freeze.json") or any(data[k] != v for k, v in frozen.items()):
        raise ValueError("Run or report does not match frozen inputs")
    index = {t["id"]: t for t in data["trials"]}
    if len(index) != len(plan["trials"]):
        raise ValueError("Incomplete trial matrix")
    result = {}
    for trial in plan["trials"]:
        key = trial["id"]
        if len(key) != 12 or any(c not in "0123456789abcdef" for c in key):
            raise ValueError("Invalid trial ID")
        row = index[key]
        path = folder / key
        usage, _ = report.observe(path)
        label = ("arm", "case", "repeat")
        if any(row[k] != trial[k] for k in label) or any(row[k] != v for k, v in usage.items()):
            raise ValueError("Trial or usage differs from observed evidence")
        with (path / "events.jsonl").open(encoding="utf-8-sig") as stream:
            stats = command_groups(map(json.loads, stream))
        if stats["commands"] != usage["commands"]:
            raise ValueError("Command count differs from evidence")
        stats.update({k: usage[k] for k in ("input", "cached", "uncached", "output")})
        pair = tuple(trial[k] for k in label)
        if pair in result:
            raise ValueError("Duplicate trial label")
        result[pair] = stats
    return result


def summarize(before, after, arms):
    keys = [key for key in before if key[0] in arms]
    if not keys:
        raise ValueError("Missing trial arm")

    def totals(rows):
        return {field: sum(rows[key][field] for key in keys) for field in rows[keys[0]]}

    changes = {name: dict(trials=0, input_delta=0, input_increases=0)
               for name in ("fewer", "same", "more")}
    for key in keys:
        diff = after[key]["groups"] - before[key]["groups"]
        group = changes["fewer" if diff < 0 else "more" if diff > 0 else "same"]
        delta = after[key]["input"] - before[key]["input"]
        group["trials"] += 1
        group["input_delta"] += delta
        group["input_increases"] += int(delta > 0)
    return dict(before=totals(before), after=totals(after), by_group_change=changes)


def compare(first, second):
    a, b = [report.read(folder / "report.json") for folder in (first, second)]
    report.compare(a, b)
    if a["plan_sha256"] == b["plan_sha256"]:
        raise ValueError("Supply two different runs")
    old, new = profile(first, a), profile(second, b)
    return dict(plans=[a["plan_sha256"], b["plan_sha256"]],
                arms={arm: summarize(old, new, arm) for arm in ("A", "B", "C", "BC")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.before, args.after), indent=2))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
