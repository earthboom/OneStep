"""Blind review, verify handoffs and evaluate reviewed SQLite queries."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3
from statistics import mean

import report
import retention as bench
import run


def collect(folder, pin):
    path = folder / "plan.json"
    if run.digest(path) != pin:
        raise ValueError("Plan digest mismatch")
    plan = report.read(path)
    if plan["model"] != bench.baseline.MODEL or any(plan[k] != v for k, v in bench.protocol().items()):
        raise ValueError("Protocol drift or dry run")
    expected = [(c["id"], r, a) for c, r, a in bench.baseline.schedule(plan["cases"])]
    if [(t["case"], t["repeat"], t["arm"]) for t in plan["trials"]] != expected:
        raise ValueError("Missing or reordered trials")
    cases = {c["id"]: c for c in plan["cases"]}
    threads, answers = set(), {}
    for t in plan["trials"]:
        if list(t["ids"]) != list(bench.STAGES):
            raise ValueError("Wrong stage order")
        previous = None
        for stage, key in t["ids"].items():
            if key in answers or not re.fullmatch("[0-9a-f]{12}", key):
                raise ValueError("Invalid session key")
            directory = folder / key
            request = bench.prompt(cases[t["case"]], plan["guides"][t["arm"]], stage, previous)
            if request != report.read(directory / "prompt.json") or run.snapshot(directory / "project"):
                raise ValueError("Changed handoff or project")
            metrics, previous = report.observe(directory)
            events = [json.loads(line) for line in (directory / "events.jsonl").read_text(encoding="utf-8-sig").splitlines()]
            starts = [e["thread_id"] for e in events if e["type"] == "thread.started"]
            items = [e["item"]["type"] for e in events if e["type"].startswith("item.")]
            if (len(starts) != 1 or not starts[0] or starts[0] in threads or metrics["commands"]
                    or any(kind not in ("agent_message", "reasoning") for kind in items)):
                raise ValueError("Expected fresh no-tool session")
            threads.add(starts[0])
            answers[key] = dict(case=t["case"], stage=stage, answer=previous, metrics=metrics,
                                fingerprint=report.fingerprint(previous), prompt=report.fingerprint(request))
    return plan, answers


def blind(answers):
    return {key: dict(case=a["case"], stage=a["stage"], answer=a["answer"], fingerprint=a["fingerprint"],
                      **({"reviewed": False} if a["stage"] == "implementation" else {"missed": None, "reason": ""}))
            for key, a in sorted(answers.items())}


def probe(case, check, sql):
    # Only trusted local schemas and frozen fixtures. One bounded read of a reviewed query.
    db = sqlite3.connect(":memory:")
    tables = set()

    def authorize(action, name, arg, database, source):
        if (action == sqlite3.SQLITE_SELECT or action == sqlite3.SQLITE_READ and name in tables
                or action == sqlite3.SQLITE_FUNCTION and arg in
                {"ifnull", "coalesce", "iif", "sum", "total", "count", "min", "max", "row_number",
                 "rank", "dense_rank", "nullif", "abs", "printf", "format", "first_value"}):
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    try:
        for schema, rows in zip(case["schema"], check["rows"]):
            db.execute(schema)
            table = schema.split("(")[0].split()[-1]
            tables.add(table)
            if rows:
                marks = ",".join("?" for _ in rows[0])
                db.executemany(f"INSERT INTO {table} VALUES ({marks})", rows)
        db.execute("PRAGMA query_only=ON")
        if hasattr(db, "setlimit"):
            db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 100000)
            db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
        db.set_authorizer(authorize)
        db.set_progress_handler(lambda: 1, 200000)
        return [list(row) for row in db.execute(sql).fetchmany(len(check["want"]) + 1)]
    finally:
        db.close()


def query_score(case, sql):
    failed = []
    if len(sql) <= 12000 and re.match(r"\s*(?:SELECT|WITH)\b", sql, re.I):
        try:
            for i, check in enumerate(case["checks"], 1):
                if probe(case, check, sql) != check["want"]:
                    failed.append(i)
            return failed, "Ordered row mismatch" if failed else ""
        except (sqlite3.Error, ValueError, OverflowError) as error:
            return list(range(1, len(case["checks"]) + 1)), str(error)
    return list(range(1, len(case["checks"]) + 1)), "Expected a single read query"


def grade(case, answer, rating):
    for key in ("case", "stage", "fingerprint", "answer"):
        if answer[key] != rating[key]:
            raise ValueError("Stale review")
    if answer["stage"] == "implementation":
        if rating.get("reviewed") is not True:
            raise ValueError("Review the SQL before execution")
        missed, reason = query_score(case, answer["answer"])
    else:
        missed, reason = rating["missed"], rating["reason"]
        if (not isinstance(missed, list) or not isinstance(reason, str) or (missed and not reason.strip())
                or any(type(i) is not int or not 1 <= i <= len(case["checks"]) for i in missed)
                or len(set(missed)) != len(missed)):
            raise ValueError("Missing rule decisions or rationale")
    return dict(**answer, missed=missed, reason=reason)


def summary(rows):
    total = kept = complete = final = recovered = 0
    first, passed, regained, lost = Counter(), Counter(), Counter(), Counter()
    for row in rows:
        previous, seen = set(), set()
        total += row["rules"]
        for stage in bench.STAGES:
            missing = set(row["results"][stage]["missed"])
            passed[stage] += row["rules"] - len(missing)
            first[stage] += len(missing - seen)
            lost[stage] += len(missing - previous)
            regained[stage] += len(previous - missing)
            seen.update(missing)
            previous = missing
        kept += row["rules"] - len(seen)
        recovered += len(seen - previous)
        complete += not seen
        final += not previous
    costs = {}
    for group in [*bench.STAGES, "workflow"]:
        samples = [[v["metrics"] for s, v in r["results"].items() if s == group or group == "workflow"] for r in rows]
        costs[group] = {k: round(mean(sum(m[k] for m in sample) for sample in samples), 2)
                        for k in ("input", "cached", "uncached", "output", "seconds")}
    return dict(workflows=len(rows), total=total, passed=passed, uninterrupted=kept, first=first, lost=lost,
                regained=regained, recovered_at_end=recovered, complete=complete, final=final, mean=costs)


def score(plan, answers, ratings, pin):
    if ratings.keys() != answers.keys():
        raise ValueError("Incomplete review set")
    cases = {c["id"]: c for c in plan["cases"]}
    rows = []
    for t in plan["trials"]:
        case = cases[t["case"]]
        results = {s: grade(case, answers[k], ratings[k]) for s, k in t["ids"].items()}
        rows.append(dict(case=t["case"], repeat=t["repeat"], arm=t["arm"], rules=len(case["checks"]), results=results))
    stats = {}
    for arm in bench.baseline.ARMS:
        group = [r for r in rows if r["arm"] == arm]
        stats[arm] = summary(group)
        stats[arm]["rounds"] = [summary([r for r in group if r["repeat"] == i])["uninterrupted"] for i in (1, 2, 3)]
    return dict(plan=pin, model=plan["model"], cli=plan["cli"], python=plan["python"], sqlite=sqlite3.sqlite_version,
                files=plan["files"], guides=plan["guides"], rubric=plan["rubric"], summary=stats, trials=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("digest")
    parser.add_argument("output", type=Path)
    parser.add_argument("--ratings", type=Path, help="Without this option, export a blind worksheet only")
    args = parser.parse_args()
    manifest, records = collect(args.folder.resolve(), args.digest)
    result = (score(manifest, records, report.read(args.ratings), args.digest) if args.ratings else blind(records))
    if args.output.exists():
        parser.error("Choose a fresh output path")
    run.save(args.output, result)
