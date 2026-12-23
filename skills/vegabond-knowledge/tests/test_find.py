"""Check the package-free CLI with site packages disabled."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/search.py"


class FindTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "records/code"
        self.folder.mkdir(parents=True)
        (self.folder / "R-match.md").write_text("중복 stop", encoding="utf-8")
        (self.folder / "R-match.kr.md").write_bytes(b"\xff")
        (self.folder / "index.md").write_text("STOP", encoding="utf-8")

    def find(self, *args, code=0):
        proc = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(SCRIPT), "find", "--project", str(self.root), *args],
            capture_output=True, timeout=20,
        )
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads(proc.stdout)

    def test_missing_empty_and_hit(self):
        result = self.find("--query", "중복 STOP")
        self.assertTrue(result["candidates_only"])
        missing, hit = result["stores"]
        self.assertTrue(missing["missing"])
        self.assertEqual(hit["paths"], ["records/code/R-match.md"])
        empty = self.find("--query", "none", "--store", "records")["stores"][0]
        self.assertFalse(empty["missing"])
        self.assertEqual(empty["total"], 0)
        self.assertFalse((self.root / ".cache").exists())

    def test_selected_store_only_and_error(self):
        (self.root / "knowledge/code").mkdir(parents=True)
        (self.root / "knowledge/code/K-bad.md").write_bytes(b"\xff")
        (self.folder / "R-aaa.md").write_text("R-match", encoding="utf-8")
        result = self.find("--query", "r-MATCH", "--store", "records", "--limit", "1")
        self.assertEqual(result["stores"][0]["paths"], ["records/code/R-match.md"])
        self.assertEqual(result["stores"][0]["total"], 2)
        self.assertFalse(self.find("--query", "stop", code=2)["ok"])
