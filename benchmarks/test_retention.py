"""Independent fixture controls and handoff checks. No CLI calls."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_retention as check
import report
import retention as bench
import retention_diagnostic as diagnostic
import run

CASES = {c["id"]: c for c in report.read(bench.SOURCE)}
RENEW = """SELECT r.id FROM renewal r
WHERE day<=100 AND NOT EXISTS
 (SELECT 1 FROM renewal n WHERE n.member=r.member AND n.day<=100
 AND (n.day>r.day OR (n.day=r.day AND n.id>r.id)))
AND state='active' AND consent=1 AND coalesce(blocked,0)=0
AND 100-day >= CASE WHEN vip=1 THEN 7 ELSE 30 END ORDER BY day,id"""
STOCK = """SELECT id, max(0, coalesce((SELECT sum(coalesce(qty,0) *
 CASE kind WHEN 'in' THEN 1 WHEN 'out' THEN -1 ELSE 0 END)
 FROM movement WHERE sku=i.id AND day>=10 AND day<20 AND voided IS NOT 1),0)
 - CASE WHEN zone='cold' THEN 0 ELSE coalesce(reserve,2) END) AS available
FROM item i WHERE active=1 ORDER BY available DESC,id"""
DISPATCH = """WITH eligible AS (
 SELECT *, row_number() OVER (
 PARTITION BY route,owner,CASE WHEN owner IS NULL THEN id END
 ORDER BY coalesce(urgent,0) DESC,coalesce(score,0) DESC,id) AS first_job
 FROM job WHERE state='ready' AND hold IS NOT 1 AND (due<=15 OR urgent=1)
), ranked AS (
 SELECT *, row_number() OVER (PARTITION BY route
 ORDER BY coalesce(urgent,0) DESC,coalesce(score,0) DESC,id) AS pos
 FROM eligible WHERE first_job=1
) SELECT id FROM ranked WHERE pos<=2 ORDER BY route,pos"""
QUERIES = {"renew": RENEW, "stock": STOCK, "dispatch": DISPATCH}


class Fixtures(unittest.TestCase):
    def test_controls(self):
        for name, query in QUERIES.items():
            self.assertEqual(check.query_score(CASES[name], query), ([], ""))
            self.assertEqual(len(check.query_score(CASES[name], "SELECT 0 WHERE 0")[0]), 8)

    def test_discriminators(self):
        mutations = {
            "renew": [("n.day<=100", "n.day<100"), ("n.id>r.id", "n.id<r.id"),
                      ("n.member", "n.state='active' AND n.member"), ("30", "29"), ("7", "8"),
                      ("consent=1", "1"), ("coalesce(blocked,0)", "blocked"), ("day,id", "id")],
            "stock": [("active=1", "1"), ("day<20", "day<=20"), ("voided IS NOT 1", "voided<>1"),
                      ("ELSE 0 END)", "ELSE 1 END)"), ("reserve,2", "reserve,0"),
                      ("max(0,", "max(-10,"), ("zone='cold'", "0"), ("DESC,id", "DESC,id DESC")],
            "dispatch": [("hold IS NOT 1", "hold<>1"), ("due<=15", "due<15"), ("OR urgent=1", ""),
                         ("score,0", "score,-2"), ("PARTITION BY route,owner", "PARTITION BY owner"),
                         ("THEN id", "THEN 0"), ("pos<=2", "pos<=3"), ("route,pos", "pos,route")],
        }
        for name, edits in mutations.items():
            for i, (old, new) in enumerate(edits, 1):
                with self.subTest(case=name, rule=i):
                    missed, reason = check.query_score(CASES[name], QUERIES[name].replace(old, new))
                    self.assertEqual(reason, "Ordered row mismatch")
                    self.assertIn(i, missed)

    def test_no_side_effects(self):
        for sql in ["DELETE FROM renewal", "WITH x AS (SELECT 1) DELETE FROM renewal",
                    "SELECT load_extension('x')", "SELECT 1; SELECT 2", "SELECT * FROM sqlite_master"]:
            self.assertEqual(len(check.query_score(CASES["renew"], sql)[0]), 8)

    def test_blind_and_review(self):
        a = dict(stage="implementation", case="renew", answer=RENEW, fingerprint=report.fingerprint(RENEW),
                 arm="old", repeat=2, metrics={})
        r = check.blind({"id": a})["id"]
        self.assertFalse(set(r) & {"arm", "repeat", "metrics"})
        with self.assertRaises(ValueError):
            check.grade(CASES["renew"], a, r)
        r.update(reviewed=True, answer="SELECT 0")
        with self.assertRaises(ValueError):
            check.grade(CASES["renew"], a, r)
        a.update(stage="plan")
        r = check.blind({"id": a})["id"]
        for missed in (None, [1], [False], [0], [9], [2, 2]):
            r.update(missed=missed, reason="" if missed == [1] else "test")
            with self.assertRaises(ValueError):
                check.grade(CASES["renew"], a, r)

    def test_loss_recovery_and_relapse(self):
        metrics = dict(input=10, cached=6, uncached=4, output=3, seconds=1)
        results = {s: dict(missed=m, metrics=metrics) for s, m in zip(bench.STAGES, [[1, 3], [2], [1, 4]])}
        stats = check.summary([dict(rules=8, results=results)])
        self.assertEqual(stats["uninterrupted"], 4)
        self.assertEqual(list(stats["first"].values()), [2, 1, 1])
        self.assertEqual(list(stats["lost"].values()), [2, 1, 2])
        self.assertEqual(list(stats["regained"].values()), [0, 2, 1])
        self.assertEqual(stats["recovered_at_end"], 2)
        self.assertEqual(stats["mean"]["workflow"]["uncached"], 12)

    def test_replay_handoffs(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(bench.subprocess, "run"):
            folder = Path(tmp) / "run"
            plan = bench.prepare(folder)
            plan.update(model=bench.baseline.MODEL)
            run.save(folder / "plan.json", plan)
            pin = run.digest(folder / "plan.json")
            for t in plan["trials"]:
                previous = None
                for stage, key in t["ids"].items():
                    d = folder / key
                    request = bench.prompt(CASES[t["case"]], plan["guides"][t["arm"]], stage, previous)
                    self.assertNotIn("want", request)
                    run.save(d / "prompt.json", request)
                    previous = key
                    (d / "answer.txt").write_text(key, encoding="utf8")
                    events = [dict(type="thread.started", thread_id=key),
                              dict(type="item.completed", item=dict(type="agent_message", text=key)),
                              dict(type="turn.completed", usage=dict(input_tokens=5, cached_input_tokens=2, output_tokens=1))]
                    (d / "events.jsonl").write_text("\n".join(map(json.dumps, events)), encoding="utf8")
                    run.save(d / "execution.json", dict(exit=0, unchanged=True, seconds=1,
                             events=run.digest(d / "events.jsonl"), answer=run.digest(d / "answer.txt")))
            self.assertEqual(len(check.collect(folder, pin)[1]), 54)
            with self.assertRaisesRegex(ValueError, "digest"):
                check.collect(folder, "wrong")
            run.save(d / "prompt.json", "different previous answer")
            with self.assertRaisesRegex(ValueError, "handoff"):
                check.collect(folder, pin)
            run.save(d / "prompt.json", request)
            (d / "answer.txt").write_text("tampered", encoding="utf8")
            with self.assertRaisesRegex(ValueError, "Evidence"):
                check.collect(folder, pin)

    def test_published_results(self):
        data = report.read(run.HERE / "results/2026-12-15-retention.json")
        observed = diagnostic.diagnose(data)
        self.assertEqual(observed, report.read(run.HERE / "results/2026-12-15-retention-diagnostic.json"))
        self.assertEqual(check.probe(CASES["dispatch"], diagnostic.NULL_PRIORITY, DISPATCH),
                         diagnostic.NULL_PRIORITY["want"])
        self.assertEqual(len(observed["observations"]), 6)
        self.assertEqual(data["plan"], "da6ac7ad34273064a9093769b3cad424d215a4d13f178f13e9f3bf639fe75e5c")
        expected = [(c["id"], r, a) for c, r, a in bench.baseline.schedule(list(CASES.values()))]
        self.assertEqual([(r["case"], r["repeat"], r["arm"]) for r in data["trials"]], expected)
        for row in data["trials"]:
            previous = None
            case = CASES[row["case"]]
            self.assertEqual(row["rules"], len(case["checks"]))
            self.assertEqual(list(row["results"]), list(bench.STAGES))
            for stage, a in row["results"].items():
                request = bench.prompt(case, data["guides"][row["arm"]], stage, previous)
                self.assertEqual(report.fingerprint(request), a["prompt"])
                self.assertEqual(report.fingerprint(a["answer"]), a["fingerprint"])
                self.assertEqual((a["case"], a["stage"]), (case["id"], stage))
                if stage == "implementation":
                    self.assertEqual(check.query_score(case, a["answer"]), (a["missed"], a["reason"]))
                else:
                    raw = {k: v for k, v in a.items() if k not in ("reason", "missed")}
                    self.assertEqual(check.grade(case, raw, a), a)
                previous = a["answer"]
        for arm in bench.baseline.ARMS:
            rows = [r for r in data["trials"] if r["arm"] == arm]
            summary = check.summary(rows)
            summary["rounds"] = [check.summary([r for r in rows if r["repeat"] == i])["uninterrupted"]
                                 for i in (1, 2, 3)]
            self.assertEqual(summary, data["summary"][arm])


if __name__ == "__main__":
    unittest.main()
