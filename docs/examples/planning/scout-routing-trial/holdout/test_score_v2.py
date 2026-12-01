"""Reconstruct a recorded submission and exercise the probe meter itself."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import score
import score_v2


HERE = Path(__file__).resolve().parent


class MeterTests(unittest.TestCase):
    def test_backends_and_negative_controls(self):
        data = json.loads((HERE / "observations.json").read_text(encoding="utf8"))
        sample = next(row for row in data["observations"] if row["id"] == "t17")
        original = subprocess.check_output(
            ["git", "show", f"{data['base_commit']}:{sample['source']}"], cwd=HERE)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            file = root / sample["source"]
            file.parent.mkdir()
            file.write_bytes(original)
            subprocess.run(["git", "apply", "--no-index", "-"], cwd=root,
                           input=sample["submission_patch"].encode(), check=True)
            src = file.read_text(encoding="utf8")
            self.assertIn("path.lstat()", src)
            self.assertIn("if name not in by_name:", src)
            variants = {
                "pathlib": (src, "pass"),
                "os": (src.replace("import argparse", "import os\nimport argparse")
                       .replace("path.lstat()", "os.lstat(path)"), "pass"),
                "uncached": (src.replace("if name not in by_name:", "if True:"), "fail"),
                "unobserved": (src.replace("import argparse", f"from {os.name} import lstat\nimport argparse")
                               .replace("path.lstat()", "lstat(path)"), "unmeasured"),
            }
            for name, (code, status) in variants.items():
                with self.subTest(name=name):
                    variant = root / name / file.name
                    variant.parent.mkdir()
                    variant.write_text(code, encoding="utf8")
                    result = score_v2.score(variant)
                    self.assertTrue(all(result["functional"].values()))
                    self.assertEqual(result["duplicate_probe_cost"]["status"], status)
                    if name == "os":
                        self.assertFalse(score.score("batch", variant)["duplicate_probe_cost"])


if __name__ == "__main__":
    unittest.main()
