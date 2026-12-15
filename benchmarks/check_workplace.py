"""Score the workplace benchmark from frozen files and public CLI evidence."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3
from statistics import mean

import check_intent
import holdout
import report
import run
import workplace


def distinct(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def routing(case, stage, text):
    key = case["key"][stage]
    try:
        obj = json.loads(text, object_pairs_hook=distinct)
    except (ValueError, RecursionError):
        return [False] * 6, "Invalid JSON"
    if not isinstance(obj, dict) or not isinstance(obj.get("reasons"), dict):
        return [False] * 6, "Invalid structure"
    reasons = obj["reasons"]
    order = obj.get("order")
    left = obj.get("left")
    shape = (obj.keys() == key.keys() and reasons.keys() == key["reasons"].keys()
             and type(left) is int and isinstance(order, list) and all(type(v) is int for v in order))

    def correct(ids):
        return all(reasons.get(i) == key["reasons"][i] for i in ids)

    codes = key["reasons"]
    priority = ["9", "13", "12", "11"]
    wanted = [int(i) for i in priority if codes[i] == "LOAD"]
    checks = [shape, correct(["4", "15", "3", "5", "8"]),
              correct(priority) and isinstance(order, list) and order[:len(wanted)] == wanted,
              reasons == codes, order == key["order"], type(left) is int and left == key["left"]]
    wrong = sorted(i for i in codes if reasons.get(i) != codes[i])
    return checks, "Mismatched scan codes: " + (",".join(wrong) or "none")


def expected(probe, stage):
    _, cut, shops, sales, refunds = probe
    rows = []
    for shop, active in shops:
        if not active:
            continue
        count = net = 0
        for sale, owner, paid, gross in sales:
            if shop != owner or paid is None or paid >= cut:
                continue
            deducted = sum(amount for _, ref, when, amount, state in refunds
                           if ref == sale and state == "posted" and (when < cut or (stage and when == cut)))
            amount = max(0, gross - deducted)
            net += amount
            count += int(not stage or amount > 0 or gross == 0)
        rows.append((shop, count, net))
    return sorted(rows, key=lambda row: (-row[2], row[0]))


def authorize(action, name, arg, db, trigger):
    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ and name in ("shop", "sale", "refund"):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and arg not in ("load_extension", "readfile", "writefile"):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def probe_sql(schema, probe, sql):
    _, cut, shops, sales, refunds = probe
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(schema)
        db.executemany("INSERT INTO shop VALUES (?,?)", shops)
        db.executemany("INSERT INTO sale VALUES (?,?,?,?)", sales)
        db.executemany("INSERT INTO refund VALUES (?,?,?,?,?)", refunds)
        db.execute("PRAGMA query_only=ON")
        if hasattr(db, "setlimit"):
            db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 100000)
            db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
        db.set_authorizer(authorize)
        db.set_progress_handler(lambda: 1, 200000)
        cursor = db.execute(sql, {"cut": cut})
        return [c[0] for c in cursor.description], cursor.fetchmany(len(shops) + 1)
    finally:
        db.close()


def settlement(case, stage, text):
    # Only evaluate reviewed output in an in-memory database with trusted, fixed fixtures.
    fence = re.fullmatch(r"```(?:sql|sqlite)?\s*\n(.*)\n```", text.strip(), re.S | re.I)
    sql = (fence[1] if fence else text).strip()
    if len(sql) > 12000 or not re.match(r"(?:--[^\n]*\n\s*|/\*.*?\*/\s*)*(?:SELECT|WITH)\b", sql, re.I | re.S):
        return [False] * 6, "Expected one read query"
    interface = not fence and ":cut" in sql
    outcomes, failed = [], []
    for probe in case["probes"]:
        try:
            columns, actual = probe_sql(case["files"]["schema.sql"], probe, sql)
        except (sqlite3.Error, ValueError, OverflowError):
            return [False] * 6, "Query rejected or execution failed"
        interface = interface and columns == ["shop_id", "orders", "net"]
        correct = actual == expected(probe, stage)
        outcomes.append(correct)
        if not correct:
            failed.append(probe[0])
    return [interface] + outcomes, "Failed datasets: " + (", ".join(failed) or "none")


def notice(stage, text, rating):
    bits, _, reason = rating.partition(" ")
    if not re.fullmatch("[01]{6}", bits) or not reason.strip():
        raise ValueError("Supply six binary judgments and a sanitized reason")
    checks = [v == "1" for v in bits]
    if len(text) > (300 if stage else 330):
        checks[0] = False
    return checks, reason


def evidence(folder):
    frozen = report.read(folder / "freeze.json")["plan"]
    if run.digest(folder / "plan.json") != frozen:
        raise ValueError("Changed plan")
    plan = report.read(folder / "plan.json")
    guides = workplace.validate(plan)
    if plan["model"] != holdout.MODEL or plan["lanes"] != workplace.LANES:
        raise ValueError("Expected a live run")
    for name, path in (("engine", run.HERE / "run.py"), ("observer", run.HERE / "report.py"),
                       ("launcher", run.ROOT / "tools/codex_cli.py")):
        if run.digest(path) != plan[name]:
            raise ValueError("Changed " + name)
    items = {}
    cases = {c["id"]: c for c in plan["cases"]}
    for t in plan["trials"]:
        prompt = t["prompt"]
        case = cases[t["case"]]
        for stage, key in enumerate((t["id"], t["follow"])):
            path = folder / key
            if (run.snapshot(path / "project") != t["files"]
                    or report.read(path / "request.json") != {"prompt": prompt}):
                raise ValueError("Changed project or draft replay " + key)
            metrics, answer = report.observe(path)
            row = dict(id=key, case=t["case"], stage=stage, arm=t["arm"], repeat=t["repeat"],
                       observed=check_intent.guide_observed(path), characters=len(answer),
                       execution=run.digest(path / "execution.json"), **metrics)
            items[key] = row, case, answer
            if not stage:
                prompt = workplace.revision(case, answer)
    return plan, guides, items


def summarize(rows):
    result = {}
    for arm in ("old", "new"):
        sample = [r for r in rows if r["arm"] == arm]
        rounds = {}
        for row in sample:
            rounds.setdefault((row["case"], row["repeat"]), {})[row["stage"]] = row["passed"]
        transitions = Counter((p[0], p[1]) for p in rounds.values())
        result[arm] = dict(drafts=sum(p[0] for p in rounds.values()), finals=sum(p[1] for p in rounds.values()),
                           both=transitions[True, True], lost=transitions[True, False],
                           recovered=transitions[False, True], neither=transitions[False, False],
                           checks=sum(sum(r["checks"]) for r in sample),
                           observed=sum(r["observed"] for r in sample),
                           tokens=round(mean(r["input"] + r["output"] for r in sample), 1),
                           uncached=round(mean(r["uncached"] for r in sample), 1),
                           seconds=round(mean(r["seconds"] for r in sample), 2))
    return result


def collect(folder, ratings=None):
    plan, guides, items = evidence(folder)
    if ratings is None:
        for key, (row, case, answer) in sorted(items.items()):
            print(key, case["id"], row["stage"], len(answer), *case["checks"], answer, sep="\n")
            if row["case"] == "settlement":
                print("Fingerprint", report.fingerprint(answer))
        return
    if set(ratings) != {k for k, (r, _, _) in items.items() if r["case"] != "routing"}:
        raise ValueError("Supply notice ratings and reviewed SQL hashes only")
    rows = []
    for key, (row, case, answer) in sorted(items.items()):
        stage = row["stage"]
        if row["case"] == "routing":
            checks, reason = routing(case, stage, answer)
        elif row["case"] == "settlement":
            if ratings[key] != report.fingerprint(answer):
                raise ValueError("Unreviewed SQL " + key)
            checks, reason = settlement(case, stage, answer)
        else:
            checks, reason = notice(stage, answer, ratings[key])
        # Keep stale-draft controls out of the actual answer scores.
        if not stage and row["case"] != "notice":
            score = routing if row["case"] == "routing" else settlement
            row["unchanged_draft_passes_revision"] = all(score(case, 1, answer)[0])
        rows.append(dict(row, checks=checks, passed=all(checks), evidence=reason))
    return dict(summary=summarize(rows), trials=rows, guides=guides, plan=run.digest(folder / "plan.json"),
                evaluator=run.digest(Path(__file__)), sqlite=sqlite3.sqlite_version,
                environment={k: plan[k] for k in ("baseline", "model", "cli", "python", "lanes", "source", "runner")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--ratings", type=Path, help="Local notice judgments and approved SQL fingerprints")
    args = parser.parse_args()
    data = collect(args.folder, report.read(args.ratings) if args.ratings else None)
    if data:
        run.save(args.folder / "workplace-results.json", data)
        print(data["summary"])
