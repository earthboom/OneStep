"""Exercise the fixed bilingual corpus without running any of the declared commands."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RiskDetection(unittest.TestCase):
    def test_undeclared_risks_and_safe_neighbors(self):
        cases = json.loads(Path(__file__).with_name("risk_cases.json").read_text(encoding="utf8"))
        cases.extend(json.loads(Path(__file__).with_name("risk_paraphrases.json").read_text(encoding="utf8")))
        specs = {}
        for index, case in enumerate(cases):
            spec = dict(source="request", check="compare", scope="spelling", proof="proof",
                        targets=["note.txt"], expected="ok", risks=[])
            spec.update(case["spec"])
            if "run" in spec:
                del spec["proof"]
                spec["targets"] = [spec["run"][0]]
            specs[str(index)] = spec
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "request.json"
            path.write_text(json.dumps(specs), encoding="utf8")
            proc = subprocess.run([sys.executable, "-B", ROOT / "tools/check_evidence.py", path, "--plan"],
                                  cwd=tmp, capture_output=True, timeout=30)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            output = json.loads(proc.stdout)
        self.assertEqual(output["plan"].keys(), specs.keys())
        for index, case in enumerate(cases):
            key = str(index)
            row = output["plan"][key]
            with self.subTest(index=index, case=case):
                self.assertEqual(key in output["gaps"], bool(case["category"]))
                if case["category"]:
                    self.assertEqual(row["level"], "expanded")
                    self.assertIn("control", row["checks"])
                    self.assertEqual([s["category"] for s in row["signals"]], [case["category"]])
                else:
                    self.assertNotIn("signals", row)
                    self.assertEqual(row["level"], "focused" if "run" in specs[key] else "direct")


if __name__ == "__main__":
    unittest.main()
