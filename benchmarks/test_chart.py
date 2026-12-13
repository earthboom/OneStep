import json
from pathlib import Path
import unittest

import chart


class ChartData(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).parent / "results/2026-12-12.json"
        self.data = json.loads(path.read_text(encoding="utf-8"))

    def test_pilot(self):
        metrics, total, cases, repeats = chart.measurements(self.data)
        self.assertEqual((total, cases, repeats), (17, 5, 1))
        self.assertEqual([m["met"] for m in metrics], [14, 16, 16])
        self.assertEqual([m["tokens"] for m in metrics], [2497, 14492.8, 17643.4])
        self.assertEqual([m["seconds"] for m in metrics], [38.32, 57.03, 58.53])

    def test_repeats_use_all_checks(self):
        self.data["trials"] += [dict(row, repeat=2) for row in self.data["trials"]]
        self.data["matched"] *= 2
        for stats in self.data["arms"].values():
            stats["passed"] *= 2
            stats["omissions"] *= 2
        metrics, total, cases, repeats = chart.measurements(self.data)
        self.assertEqual((total, cases, repeats), (34, 5, 2))
        self.assertEqual([m["met"] for m in metrics], [28, 32, 32])

    def test_unfinished_report_and_stale_summary(self):
        row = self.data["trials"][0]
        row["status"] = "pending"
        with self.assertRaises(ValueError):
            chart.measurements(self.data)
        row["status"] = "scored"
        self.data["arms"]["C"]["mean"]["uncached"] = 0
        with self.assertRaises(ValueError):
            chart.measurements(self.data)
