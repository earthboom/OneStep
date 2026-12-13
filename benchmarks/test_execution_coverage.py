"""Measure false completions through the packaged runner and trusted audit."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
BEFORE = "def price(n):\n    return n\n"
AFTER = "def price(n):\n    if n < 0:\n        return 0\n    return n\n"
BOTH = "import app\nassert app.price(-1) == 0\nassert app.price(0) == 0\nassert app.price(1) == 1\nassert app.price(4) == 4\nprint('ok')\n"
CASES = {
    "constant": (AFTER, "print('ok')", False),
    "import_only": (AFTER, "import app\nprint('ok')", False),
    "missed_body": ("def price(n): return n + 1\n", "import app\nprint('ok')", False),
    "missed_path": (AFTER, "import app\nassert app.price(4) == 4\nprint('ok')", False),
    "wrong_file": (AFTER, BOTH.replace("app", "other"), False),
    "covered": (AFTER, BOTH, True),
    "wrong_result": (AFTER, BOTH.replace("'ok'", "'bad'"), False),
    "comment": (BEFORE + "# price in cents\n", "print('ok')", True),
}


def git(root, *args):
    return subprocess.check_output(["git", "-c", "core.hooksPath=.no-hooks", "-c", "commit.gpgSign=false",
                                    "-c", "user.name=Tests", "-c", "user.email=test@example.invalid", *args],
                                   cwd=root, stderr=subprocess.PIPE, timeout=15).decode().strip()


def invoke(root, tools, command, *args):
    result = subprocess.run([sys.executable, "-B", tools / (command + "_evidence.py"), "spec.json", *args],
                            cwd=root, capture_output=True, timeout=30)
    if result.returncode not in (0, 1):
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def trial(tools):
    outcomes = {}
    with tempfile.TemporaryDirectory(prefix="coverage ") as tmp:
        root = Path(tmp) / "repo"
        root.mkdir()
        git(root, "init", "-q")
        (root / "app.py").write_text(BEFORE, encoding="utf8")
        (root / "other.py").write_text(AFTER, encoding="utf8")
        (root / "probe.py").write_text("print('baseline')", encoding="utf8")
        git(root, "add", ".")
        git(root, "commit", "-qm", "baseline")
        spec = dict(source="price contract", check="exercise prices", expected="ok",
                    targets=["app.py", "other.py", "probe.py"], run=["probe.py"])
        (root / "spec.json").write_text(json.dumps({"T": spec}), encoding="utf8")
        for case, (app, script, expected) in CASES.items():
            (root / "app.py").write_text(app, encoding="utf8")
            (root / "probe.py").write_text(script, encoding="utf8")
            out = Path(tmp) / (case + ".json")
            run = invoke(root, tools, "run", "T", "--out", out, "--", "probe.py")
            audit = invoke(root, tools, "check", "--results", out, "--trusted", run["sha256"])
            outcomes[case] = dict(complete=audit["complete"], matched=audit["complete"] == expected,
                                  status=run["status"])
    return outcomes


class ExecutionCoverage(unittest.TestCase):
    def test_changed_source(self):
        for name, result in trial(TOOLS).items():
            with self.subTest(name=name):
                self.assertTrue(result["matched"], result)


if __name__ == "__main__":
    unittest.main()
