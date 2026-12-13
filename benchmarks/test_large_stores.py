from collections import Counter
import unittest

import check_large_stores as audit
import large_stores
import review_suite


class LargeStoresTest(unittest.TestCase):
    def test_balanced_corpus_preserves_targets_and_competing_incidents(self):
        for _, case, _, _ in review_suite.cases():
            with self.subTest(case=case["id"]):
                data = large_stores.populate(case)
                rows = data["entries"]
                self.assertEqual(Counter(e.get("store", "knowledge") for e in rows),
                                 {"knowledge": 500, "records": 500})
                self.assertEqual(len({e["id"] for e in rows}), 1000)
                self.assertEqual(rows[:len(case["entries"])], case["entries"])
                self.assertEqual(data["request"], case["request"])
                self.assertNotIn("batch.md", case["files"])
                self.assertTrue(all(e["source"] in data["files"] for e in rows))
                self.assertEqual(large_stores.populate(case), data)

    def test_reject_too_small_corpus(self):
        case = next(review_suite.cases())[1]
        with self.assertRaises(ValueError):
            large_stores.populate(case, 2)

    def test_inventory_counts_completed_path_lines_only(self):
        lines = ["knowledge/code/index.md", r"records\code\R-X.md"]
        body = "\r\n".join(lines + ["desk.py", "records/code/R-X.md:3:example"])
        item = dict(type="command_execution", aggregated_output=body)
        events = [dict(type=k, item=item) for k in ("item.started", "item.completed")]
        self.assertEqual(audit.inventory(events), dict(output_chars=len(body), filenames=2,
                                                       filename_chars=sum(map(len, lines))))

    def test_token_savings_do_not_offset_lost_evidence(self):
        before = dict(totals=dict(input=100, uncached=30, output=10))
        good = dict(passed=9, ordered=9, guides_ok=9, checks=36, expected=21,
                    missing=0, input=90, uncached=20, output=10)
        self.assertTrue(audit.accepted(before, dict(totals=good)))
        for field, value in dict(passed=8, ordered=8, guides_ok=8, checks=35, expected=20,
                                 missing=1, uncached=30, output=20).items():
            with self.subTest(field=field):
                changed = {**good, field: value}
                self.assertFalse(audit.accepted(before, dict(totals=changed)))
