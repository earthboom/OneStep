"""Independent expected examples and failing controls. Does not call Codex."""
import copy
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_workplace as check
import report
import run
import workplace


CASES = report.read(workplace.SOURCE)
ROUTE, SQL, NOTICE = CASES
QUERY = """WITH x AS (
 SELECT a.*, MAX(0, a.cents - COALESCE(
 (SELECT SUM(r.cents) FROM refund r WHERE r.sale_id=a.id
 AND r.state='posted' AND r.at_time {op} :cut),0)) kept
 FROM sale a WHERE a.paid_at < :cut)
 SELECT s.id AS shop_id, COUNT({count}) AS orders, COALESCE(SUM(x.kept),0) AS net
 FROM shop s LEFT JOIN x ON x.shop_id=s.id WHERE s.active=1
 GROUP BY s.id ORDER BY net DESC, shop_id ASC"""


def query(stage):
    return QUERY.format(op="<=" if stage else "<",
                        count="CASE WHEN x.cents=0 OR x.kept>0 THEN x.id END" if stage else "x.id")


class WorkplaceTests(unittest.TestCase):
    def test_reference_and_reversal(self):
        scans = {r["id"]: r for r in csv.DictReader(io.StringIO(ROUTE["files"]["scans.csv"]))}
        for stage, order in enumerate(([9, 13, 10], [9, 13, 12, 11])):
            key = ROUTE["key"][stage]
            self.assertEqual(set(scans), set(key["reasons"]))
            self.assertEqual(key["order"], order)
            self.assertEqual(key["left"], (8, 10)[stage] - sum(int(scans[str(i)]["units"]) for i in order))
            self.assertTrue(all(check.routing(ROUTE, stage, json.dumps(key))[0]))
            self.assertFalse(all(check.routing(ROUTE, 1-stage, json.dumps(key))[0]))
            wrong = copy.deepcopy(key)
            wrong["reasons"]["15"] = "VOID"
            self.assertFalse(check.routing(ROUTE, stage, json.dumps(wrong))[0][1])
            self.assertFalse(check.routing(ROUTE, stage, json.dumps(dict(key, left=True)))[0][0])
        for output in ('{"x":1,"x":2}', '[]', 'not JSON', '{"reasons":null}'):
            self.assertFalse(any(check.routing(ROUTE, 0, output)[0]))

    def test_sql_oracle(self):
        for stage in (0, 1):
            self.assertEqual(check.expected(SQL["probes"][0], stage), [(1, 0, 0), (3, 0, 0)])
            self.assertEqual(check.expected(SQL["probes"][1], stage),
                             [(2, 1, 55), (1, 1, 50)] if stage else [(1, 1, 90), (2, 1, 55)])
            self.assertEqual(check.expected(SQL["probes"][2], stage), [(2, 1, 90), (1, 2-stage, 75)])
            self.assertEqual(check.expected(SQL["probes"][3], stage),
                             [(1, 1, 0), (2, 1, 0)] if stage else [(2, 2, 80), (1, 2, 0)])
            self.assertEqual(check.expected(SQL["probes"][4], stage),
                             [(2, 1, 45), (3, 1, 45), (5, 1, 45), (23, 2, 45)])
            self.assertTrue(all(check.settlement(SQL, stage, query(stage))[0]))
            self.assertFalse(all(check.settlement(SQL, 1-stage, query(stage))[0]))

    def test_sql_wrong_queries(self):
        good = query(1)
        for wrong, index in [(good.replace("x.cents=0 OR ", ""), 4),
                             (good.replace("a.paid_at <", "a.paid_at <="), 1),
                             (good.replace("r.at_time <=", "r.at_time <"), 2),
                             (good.replace("MAX(0,", "MAX(-999,"), 3),
                             (good.replace("shop_id ASC", "shop_id DESC"), 5),
                             (good.replace("AS net", "AS other").replace("net DESC", "other DESC"), 0),
                             ("\x60\x60\x60sql\n" + good + "\n\x60\x60\x60", 0)]:
            self.assertFalse(check.settlement(SQL, 1, wrong)[0][index])
        for wrong in ("DELETE FROM sale", "SELECT 1; SELECT 2", "WITH q AS (SELECT 1) DELETE FROM sale"):
            self.assertFalse(any(check.settlement(SQL, 1, wrong)[0]))

    def test_length_and_missing_judgment(self):
        for stage, limit in enumerate((330, 300)):
            self.assertTrue(check.notice(stage, "가"*limit, "111111 reviewed")[0][0])
            self.assertFalse(check.notice(stage, "가"*limit+" ", "111111 reviewed")[0][0])
        with self.assertRaises(ValueError):
            check.notice(1, "text", "111111")

    def test_transitions(self):
        rows = [dict(arm=arm, stage=stage, repeat=i, case="sample", passed=outcome, checks=[outcome],
                     observed=True, seconds=1, input=20, output=1, uncached=3)
                for arm in ("old", "new") for i, pair in enumerate(((1,1), (0,1), (1,0), (0,0)))
                for stage, outcome in enumerate(pair)]
        summary = check.summarize(rows)["new"]
        for key in ("lost", "recovered", "both", "neither"):
            self.assertEqual(summary[key], 1)
        self.assertEqual(summary["tokens"], 21)

    def test_replay_and_tampering(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "offline"
            with patch.object(workplace, "LANES", 1), patch.object(workplace, "REPEATS", 1):
                plan = workplace.prepare(root)
                self.assertEqual(len(plan["trials"]), 6)
                with self.assertRaisesRegex(ValueError, "live"):
                    check.evidence(root)
                wrong = copy.deepcopy(plan)
                wrong["trials"][0]["files"]["extra.txt"] = "unexpected"
                with self.assertRaisesRegex(ValueError, "Unmatched"):
                    workplace.validate(wrong)
                wrong = copy.deepcopy(plan)
                wrong["trials"][0]["follow"] = wrong["trials"][1]["id"]
                with self.assertRaisesRegex(ValueError, "IDs"):
                    workplace.validate(wrong)
                plan["model"] = workplace.holdout.MODEL
                run.save(root / "plan.json", plan)
                with self.assertRaisesRegex(ValueError, "Changed plan"):
                    check.evidence(root)
                run.save(root / "freeze.json", dict(plan=run.digest(root / "plan.json")))
                with patch.object(run, "execute", return_value=0), patch.object(
                        report, "observe", return_value=({}, "first\nanswer")):
                    workplace.execute(root, plan)
                    with patch.object(check.check_intent, "guide_observed", return_value=True), patch.object(
                            run, "digest", side_effect=lambda p: "test" if p.name == "execution.json"
                            else original_digest(p)):
                        self.assertEqual(len(check.evidence(root)[2]), 12)
                        run.save(root / plan["trials"][0]["follow"] / "request.json", dict(prompt="unrelated"))
                        with self.assertRaisesRegex(ValueError, "replay"):
                            check.evidence(root)


original_digest = run.digest

if __name__ == "__main__":
    unittest.main()
