import unittest
from pathlib import Path

from check_review import failures, suite_failures, contract_before_probe
from report import read


class ReviewChecks(unittest.TestCase):
    def setUp(self):
        data = read(Path(__file__).parent / "results/2026-12-12-repeated.json")
        self.rows = [r for r in data["trials"] if r["case"] == "review"]
        self.row = next(r for r in self.rows if r["arm"] == "B" and r["repeat"] == 1)

    def test_historical_omissions_are_individually_visible(self):
        self.assertEqual(set(failures(self.rows, 3)), {"C #1 check 2", "B #3 check 3"})

    def test_control_failure_is_allowed(self):
        rows = [r for r in self.rows if r["repeat"] == 2]
        for r in rows:
            r["repeat"] = 1
        self.assertFalse(next(r for r in rows if r["arm"] == "A")["passed"])
        self.assertEqual(failures(rows, 1), {})

    def test_invalid_matrix(self):
        for rows in ([], self.rows[:-1], self.rows * 2, [r for r in self.rows if r["repeat"] < 3],
                     [dict(r, id="duplicate") for r in self.rows]):
            with self.assertRaises(ValueError):
                failures(rows, 3)

    def test_invalid_evidence_or_ratings(self):
        for change in (dict(status="blocked"), dict(status="pending"), dict(evidence=" "),
                       dict(checks=[True]), dict(passed=False), dict(repeat=True)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                failures([dict(r, **change) if r is self.row else r for r in self.rows], 3)

    def test_flags_fail_even_with_all_checks(self):
        self.row.update(critical=True, transfer=True, passed=False)
        self.assertIn("B #1 critical", failures(self.rows, 3))
        self.assertIn("B #1 transfer", failures(self.rows, 3))

    def test_published_suite_detects_holdout_failures_even_when_player_passes(self):
        base = Path(__file__).parent / "results"
        rows = read(base / "2026-12-13-review.json")["trials"]
        rows += read(base / "2026-12-13-holdout.json")["trials"]
        issues = suite_failures(rows)
        self.assertIn("handoff B #3 critical", issues)
        self.assertIn("handoff B #1 check 4", issues)
        self.assertIn("receipt C #2 check 2", issues)
        self.assertEqual(len(issues), 10)
        with self.assertRaises(ValueError):
            suite_failures([r for r in rows if r["case"] != "receipt"])

    def test_contract_output_must_precede_custom_probe(self):
        spec = dict(command="read", aggregated_output="1: The active contract.", exit_code=0)
        probe = dict(command="python -c 'from desk import move'", aggregated_output="", exit_code=0)
        def check(*items):
            return contract_before_probe(items, "The active contract.", "desk")
        self.assertTrue(check(spec, probe))
        self.assertTrue(check(dict(spec, command="rg 'from desk' desk.py ."), probe))
        self.assertFalse(check(probe, spec))
        self.assertFalse(check(dict(spec, exit_code=1), probe))
        self.assertFalse(check(dict(spec, aggregated_output="current.md"), probe))
        self.assertFalse(check(spec))
