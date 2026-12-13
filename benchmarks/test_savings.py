import copy
from pathlib import Path
import unittest

from check_savings import assess, read


class Savings(unittest.TestCase):
    def setUp(self):
        self.first = read(Path(__file__).parent / "results/2026-12-12.json")
        self.second = copy.deepcopy(self.first)
        self.second["plan_sha256"] = "fixture"
        self.second["trials"].reverse()
        for row in self.second["trials"]:
            if row["arm"] in "BC":
                row["input"] -= 10
                row["uncached"] -= 10
        self.review = next(r for r in self.second["trials"] if r["arm"] == "C" and r["case"] == "review")

    def test_matched_rows_and_unchanged_control(self):
        result = assess(self.first, self.second)
        self.assertTrue(result["ok"])
        self.assertFalse(result["arms"]["A"]["reduced"])
        a, b = result["arms"]["C"]["totals_before_after"]["input_plus_output"]
        self.assertEqual(a - b, 50)

    def test_same_pass_and_omission_counts_can_hide_lost_check(self):
        self.review["checks"] = [True, True, False, True]
        result = assess(self.first, self.second)
        self.assertFalse(result["ok"])
        self.assertEqual(result["arms"]["C"]["regressions"], ["review #1 check 3"])

    def test_new_transfer_on_existing_failure(self):
        self.review["transfer"] = True
        self.assertFalse(assess(self.first, self.second)["ok"])

    def test_input_saved_but_more_output(self):
        self.review["output"] += 50
        self.assertFalse(assess(self.first, self.second)["ok"])

    def test_less_total_but_more_uncached(self):
        self.review["uncached"] += 100
        self.review["cached"] -= 100
        self.assertFalse(assess(self.first, self.second)["ok"])

    def test_corrupt_usage_or_unscored_run(self):
        self.review["input"] += 1
        with self.assertRaises(ValueError):
            assess(self.first, self.second)
        self.review["input"] -= 1
        self.review["status"] = "blocked"
        with self.assertRaises(ValueError):
            assess(self.first, self.second)
