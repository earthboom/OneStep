"""Check the published stores, including provenance and required local links."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[3]
SCRIPT = PROJECT / "skills/vegabond-knowledge/scripts/catalog.py"


class PublishedReferenceTests(unittest.TestCase):
    def test_fiction_retrieval_including_wuxia_references(self):
        self.check_retrieval_cases(Path(__file__).with_name("fiction_retrieval_cases.json"))

    def test_long_form_planning_retrieval(self):
        self.check_retrieval_cases(PROJECT / "benchmarks/fiction/long-form-6/retrieval.json")

    def test_wuxia_middle_retrieval(self):
        self.check_retrieval_cases(PROJECT / "benchmarks/fiction/long-form-6/phase-6j/v2/retrieval.json")

    def test_contrivance_retrieval(self):
        self.check_retrieval_cases(PROJECT / "benchmarks/fiction/long-form-6/phase-6j/phase-g/retrieval.json")

    def test_bond_revision_retrieval(self):
        self.check_retrieval_cases(PROJECT / "benchmarks/fiction/long-form-6/phase-6j/phase-h/retrieval.json")

    def check_retrieval_cases(self, cases):
        run = subprocess.run(
            [sys.executable, "-B", str(SCRIPT.with_name("search.py")), "evaluate",
             "--project", str(PROJECT), "--no-cache", "--cases", str(cases)],
            capture_output=True, timeout=120)
        result = json.loads(run.stdout)
        self.assertEqual(result.get("total"), len(json.loads(cases.read_text(encoding="utf-8"))["cases"]))
        self.assertEqual(run.returncode, 0, [case for case in result["cases"] if not case["passed"]])

    def test_current_store_retrieves_declared_answers(self):
        tests = Path(__file__).parent
        suites = ["retrieval_cases.json", "natural_language_cases.json",
                  "incident_retrieval_cases.json",
                  "plausibility_retrieval_cases.json", "game-application/retrieval-cases.json",
                  "game-application/extended-retrieval-cases.json",
                  "game-application/native-retrieval-cases.json",
                  "benchmarks/2026-11-30-unseen-questions.json",
                  "benchmarks/2026-11-30-final-probes.json"]
        cases = [case for suite in suites
                 for case in json.loads((tests / suite).read_text(encoding="utf-8"))["cases"]]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.json"
            path.write_text(json.dumps({"cases": cases}), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, "-B", str(SCRIPT.with_name("search.py")), "evaluate",
                 "--project", str(PROJECT), "--no-cache", "--cases", str(path)],
                capture_output=True, timeout=120)
        result = json.loads(run.stdout)
        self.assertEqual(result.get("total"), len(cases), result.get("error"))
        failures = [case["name"] for case in result["cases"] if not case["passed"]]
        self.assertEqual(run.returncode, 0, failures or run.stderr)
        self.assertFalse(failures)

    def test_published_stores_pass_strict_catalog_check(self):
        run = subprocess.run(
            [sys.executable, str(SCRIPT), "check", "--project", str(PROJECT), "--strict"],
            capture_output=True, text=True, timeout=30,
        )
        self.assertTrue(run.stdout, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(run.returncode, 0, result)
        self.assertEqual(result["errors"], 0, result)


if __name__ == "__main__":
    unittest.main()
