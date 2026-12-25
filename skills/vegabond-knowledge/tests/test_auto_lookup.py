"""Test the auto route, including scope and false-positive controls."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/search.py"
ROOT = SCRIPT.parents[3]


class AutoLookupTests(unittest.TestCase):
    def cli(self, project, *args, minimal=False, code=0):
        command = [sys.executable, "-B"] + (["-S"] if minimal else [])
        result = subprocess.run(command + [str(SCRIPT), "lookup", "--project", str(project),
                                          "--no-cache", *args], capture_output=True)
        self.assertEqual(code, result.returncode, result.stderr or result.stdout[:500])
        return json.loads(result.stdout)

    def test_id_prefers_owner_and_does_not_read_unrelated_bodies(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / "records/code"
            folder.mkdir(parents=True)
            (folder / "R-ONE.md").write_text("data", encoding="utf-8")
            (folder / "R-TWO.md").write_bytes(b"R-ONE\xff")
            result = self.cli(d, "--query", "r-one", minimal=True)
            self.assertEqual(result["route"], "id")
            self.assertTrue(result["stores"][0]["missing"])
            self.assertEqual(result["stores"][1]["paths"], ["records/code/R-ONE.md"])

    def test_literal_fallback_does_not_ignore_filters(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / "knowledge/code"
            folder.mkdir(parents=True)
            (folder / "K-X.md").write_text("GetFrameCount 한글 증상", encoding="utf-8")
            (folder / "K-X.kr.md").write_bytes(b"\xff")
            for query in ("GetFrameCount", "한글 증상"):
                result = self.cli(d, "--query", query, minimal=True)
                self.assertEqual(result["route"], "literal")
                self.assertFalse(result["ranked_available"])
                self.assertIn("fallback", result)
                self.assertEqual(result["stores"][0]["total"], 1)
            error = self.cli(d, "--query", "GetFrameCount", "--scope", "other", minimal=True, code=2)
            self.assertFalse(error["ok"])
            self.assertIn("PyYAML", error["error"])

    def test_ranked_paraphrases_and_distractors(self):
        queries = ["카메라에서 멀어질 때 정점이 떨려", "원거리 버텍스가 흔들려",
                   "멀리 정점이 흔들리는 스키닝", "그림자 정점 떨림 원거리 LOD"]
        options = [v for q in queries for v in ("--query", q)]
        result = self.cli(ROOT, "--store", "knowledge", "--domain", "code", *options)
        self.assertEqual(result["route"], "ranked")
        target = "K-CODE-RTR-CAMERA-RELATIVE"
        hits = [[row["id"] for row in q["results"]] for q in result["queries"]]
        self.assertEqual([h[0] for h in hits[:2]], [target] * 2)
        for h in hits[2:]:
            self.assertNotIn(target, h)
