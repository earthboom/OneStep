"""Audit visible store evidence in the populated arm of the local review suite."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

import check_local_reads
from report import read


MATCH = re.compile(r"^(?:\.[\\/])?(?:knowledge|records)[\\/].+?\.md:\d+:")


def extra_lines(events):
    """Measure only recognizable search output. Exclude filenames and other commands."""
    counts = Counter()
    for event in events:
        if event["type"] != "item.completed" or event["item"]["type"] != "command_execution":
            continue
        for line in event["item"]["aggregated_output"].splitlines():
            if MATCH.match(line):
                counts["match_chars"] += len(line)
            elif line.lstrip().startswith("{"):
                try:
                    item = json.loads(line)
                except ValueError:
                    continue
                if isinstance(item, dict) and item.get("command") == "search":
                    counts["helper_chars"] += len(line)
    return counts


def inspect(events, texts):
    seen = check_local_reads.full_reads(events, texts)
    details = {name for name in texts if not name.endswith("/index.md")}
    catalogs = {name for name in texts if name.endswith("/index.md") and name.count("/") >= 2}
    extra = extra_lines(events)
    return dict(expected=len(details), missing=sorted(details - seen.keys()),
                repeated=sum(max(0, seen[name] - 1) for name in details),
                catalogs=sum(seen[name] for name in catalogs),
                match_chars=extra["match_chars"], helper_chars=extra["helper_chars"])


def audit(folder):
    checks = check_local_reads.audit(folder)
    rows = []
    for trial in read(folder / "plan.json")["trials"]:
        if trial["arm"] != "C":
            continue
        path = folder / trial["id"]
        texts = {}
        for name in trial["files"]:
            if (name.startswith(("knowledge/", "records/")) and name.endswith(".md")
                    and not name.endswith(".kr.md")):
                body = (path / "project" / name).read_text(encoding="utf-8-sig")
                texts[name] = " ".join(body.split())
                if not texts[name]:
                    raise ValueError("Empty fixture document")
        with (path / "events.jsonl").open(encoding="utf-8-sig") as stream:
            row = inspect([json.loads(line) for line in stream], texts)
        if row["expected"] != (3 if trial["case"] == "review" else 2):
            raise ValueError("Unexpected fixture details")
        rows.append(dict(id=trial["id"], **row))
    if len(rows) != 9:
        raise ValueError("Expected nine populated reviews")
    totals = {key: sum(row[key] for row in rows)
              for key in ("expected", "repeated", "catalogs", "match_chars", "helper_chars")}
    totals.update(missing=sum(len(row["missing"]) for row in rows),
                  catalog_reviews=sum(bool(row["catalogs"]) for row in rows),
                  search_reviews=sum(bool(row["match_chars"] or row["helper_chars"]) for row in rows))
    return dict(guidance_checks=checks, totals=totals, reviews=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = audit(args.directory)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    checks = result["guidance_checks"]
    return int(bool(checks["quality_issues"] or checks["exceptions"] or result["totals"]["missing"]))


if __name__ == "__main__":
    raise SystemExit(main())
