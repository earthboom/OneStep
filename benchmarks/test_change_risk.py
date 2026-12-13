"""Compare code-only changes in disposable Git repositories via the public planner."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).with_name("change_cases.json")


def trial(tools):
    cases = json.loads(CASES.read_text(encoding="utf8"))
    with tempfile.TemporaryDirectory(prefix="risk repo ") as tmp:
        root = Path(tmp)

        def git(*args):
            subprocess.run(["git", "-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
                            "-c", "core.hooksPath=.no-hooks", "-c", "commit.gpgSign=false", *args],
                           cwd=root, check=True, capture_output=True, timeout=15)

        git("init", "-q")
        specs = {}
        for case in cases:
            name = case["path"]
            (root / name).write_text(case["before"], encoding="utf8")
            specs[name] = dict(source="request", check="compare", scope="spelling",
                               targets=[name], expected="ok", proof="proof")
        git("add", ".")
        git("commit", "-qm", "baseline")
        for case in cases:
            (root / case["path"]).write_text(case["after"], encoding="utf8")
        git("add", "--", *(item["path"] for item in cases[::2]))
        (root / "spec").write_text(json.dumps(specs), encoding="utf8")
        result = subprocess.run([sys.executable, "-B", tools / "check_evidence.py", "spec", "--plan"],
                                cwd=root, capture_output=True, timeout=30)
        if result.returncode not in (0, 1):
            raise AssertionError(result.stderr)
        output = json.loads(result.stdout)
        counts = dict(tp=0, fp=0, tn=0, fn=0)
        for case in cases:
            name = case["path"]
            row = output["plan"][name]
            hit = name in output["gaps"]
            if hit:
                assert row["level"] == "expanded" and "control" in row["checks"], row
                assert any(s["category"] == case["category"] and s["field"] == "code"
                           for s in row["signals"]), (name, row)
            elif row["level"] != "direct":
                raise AssertionError((name, row))
            counts[("t" if hit == bool(case["category"]) else "f") + ("p" if hit else "n")] += 1
        return counts


class ChangeRisk(unittest.TestCase):
    def test_code_only_risk(self):
        self.assertEqual(trial(ROOT / "tools"), dict(tp=12, fp=0, tn=12, fn=0))


if __name__ == "__main__":
    unittest.main()
