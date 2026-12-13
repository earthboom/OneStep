"""Check full guidance reads in the three bounded review fixtures only."""
import argparse
from collections import Counter
import json
from pathlib import Path

import check_review
from report import read


EXPECTED = Counter([
    "agents/vegabond-agent.md",
    "skills/vegabond-scout/SKILL.md",
    "skills/vegabond-review/references/local-review.md",
])


def documents(project, files):
    texts = {}
    for name in files:
        if (name.startswith(("agents/", "skills/")) and name.endswith(".md")
                and not name.endswith(".kr.md")):
            body = " ".join((project / name).read_text(encoding="utf-8-sig").split())
            if body:
                texts[name] = body
    return texts


def full_reads(events, texts):
    """Count complete bodies in command output, including repeated batched reads."""
    seen = Counter()
    for event in events:
        if event["type"] != "item.completed" or event["item"]["type"] != "command_execution":
            continue
        output = " ".join(event["item"]["aggregated_output"].split())
        for name, text in texts.items():
            if text in output:
                seen[name] += output.count(text)
    return seen


def audit(folder):
    # Verify the original quality gate, frozen projects, answers and trace hashes.
    issues = check_review.check_directory(folder)
    plan = read(folder / "plan.json")
    if plan["repeats"] != 3:
        raise ValueError("Expected three rounds")
    rows = []
    for trial in plan["trials"]:
        if trial["arm"] == "A":
            continue
        path = folder / trial["id"]
        texts = documents(path / "project", trial["files"])
        with (path / "events.jsonl").open(encoding="utf-8-sig") as stream:
            seen = full_reads(map(json.loads, stream), texts)
        rows.append(dict(id=trial["id"], arm=trial["arm"], missing=list(EXPECTED - seen),
                         extra=dict(seen - EXPECTED)))
    if len(rows) != 18:
        raise ValueError("Expected 18 OneStep reviews")
    return dict(quality_issues=issues, reviews=len(rows),
                extra_reviews=sum(bool(r["extra"]) for r in rows),
                extra_reads=sum(sum(r["extra"].values()) for r in rows),
                missing_reviews=sum(bool(r["missing"]) for r in rows),
                exceptions=[r for r in rows if r["missing"] or r["extra"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.directory)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(bool(result["quality_issues"] or result["exceptions"]))


if __name__ == "__main__":
    raise SystemExit(main())
