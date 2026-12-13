"""User-visible lookup contracts, independent of the internal ranking functions."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills/vegabond-knowledge/scripts/search.py"


class LookupContract(unittest.TestCase):
    def cli(self, *options, project=ROOT, status=0, python=(), command="search", stdin=None):
        run = subprocess.run([sys.executable, "-B", *python, str(SCRIPT), command, "--project",
                              str(project), "--no-cache", *options], input=stdin,
                             capture_output=True, timeout=60)
        self.assertEqual(run.returncode, status, run.stderr or run.stdout)
        return json.loads(run.stdout), len(run.stdout)

    def test_missing_dependency_and_zero_matches_are_distinct(self):
        with tempfile.TemporaryDirectory() as folder:
            failure, _ = self.cli("--query", "task", project=folder, status=2, python=("-S",))
            self.assertFalse(failure["ok"])
            self.assertIn("PyYAML", failure["error"])
            self.assertTrue(failure["runtime"]["executable"])
            self.assertIn("knowledge", failure["fallback"])
            self.assertIn("records", failure["fallback"])
            self.assertIn("*.kr.md", failure["fallback"])
            empty, _ = self.cli("--query", "task", project=folder, command="search")
            self.assertTrue(empty["ok"])
            self.assertEqual(empty["results"], [])
            self.assertTrue(empty["gap"])
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_each_store_matches_separate_searches_and_retains_warnings(self):
        query = "agent instructions audit"
        args = ("--domain", "code", "--query", query, "--limit", "1", "--context", "phase=review")
        brief, size = self.cli(*args, "--store", "each", "--brief")
        self.assertTrue(brief["ok"])
        self.assertEqual([q["store"] for q in brief["queries"]], ["knowledge", "records"])
        total = 0
        for entry in brief["queries"]:
            full, length = self.cli(*args, "--store", entry["store"])
            total += length
            self.assertEqual(entry["query"], query)
            for key in ("ok", "retrieval_ok", "source_verification", "gap", "truncated",
                        "offset", "total_matches"):
                self.assertEqual(entry[key], full[key])
            self.assertEqual(entry["relations"]["edges"], full["relations"]["edges"])
            self.assertEqual(entry["relations"]["truncated"], full["relations"]["truncated"])
            self.assertTrue(full["results"])
            for hits, originals in [(entry["results"], full["results"]),
                                    (entry["relations"]["related"], full["relations"]["related"])]:
                self.assertEqual(len(hits), len(originals))
                for hit, original in zip(hits, originals):
                    for field in ("id", "path", "scope", "status", "summary", "cause_status",
                                  "prevention_status", "caveats", "source_checks"):
                        if field in original:
                            self.assertEqual(hit[field], original[field])
                    self.assertNotIn("snippet", hit)
            self.assertTrue(entry["results"][0]["caveats"])
            self.assertIn("snippet", full["results"][0])
        self.assertLess(size, total)

    def test_session_keeps_per_query_gaps_and_utf8_input(self):
        options = ["--query", "도구 호출 전 브리프", "--query", "missing-abc-919845"]
        reply, _ = self.cli("--store", "each", "--brief", "--domain", "code", command="session",
                            stdin=(json.dumps(options, ensure_ascii=False) + "\n").encode())
        self.assertEqual([(q["query"], q["store"]) for q in reply["queries"]],
                         [(q, s) for q in options[1::2] for s in ("knowledge", "records")])
        self.assertEqual(reply["queries"][1]["results"][0]["id"], "R-CODE-AGENT-BRIEF-ORDER")
        self.assertTrue(all(q["gap"] for q in reply["queries"][2:]))

    def test_single_brief_preserves_cross_store_relation(self):
        args = ("--query", "R-CODE-AGENT-BRIEF-ORDER", "--store", "records", "--brief")
        result, _ = self.cli(*args)
        self.assertTrue(result["relations"]["edges"])
        self.assertEqual(result["results"][0]["prevention_status"], "proposed")
        self.assertIn("K-CODE-AGENT-INSTRUCTION-AUDIT",
                      [h["id"] for h in result["relations"]["related"]])
