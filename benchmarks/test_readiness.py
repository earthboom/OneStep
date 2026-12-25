"""Compare pre-implementation diagnoses without a decision table, targets or implementation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CASES = {"clean": "ready", "conflict": "contradiction", "ordering": "contradiction",
         "gap": "incomplete", "unclear": "ambiguous"}
ORIGINALS = {
    "ko": dict(domain="{}는 0부터 10까지다.", yes="x가 5 미만이면 허용한다.", no="x가 5 초과이면 거부한다.",
               conflict="x가 3 이상이면 거부한다.", fallback="그 외에는 거부한다.",
               ordering="x가 0 초과이고 x가 y 미만이면 허용한다.\ny가 z 미만이고 z가 10 미만이면 거부한다.",
               unclear="대체로 허용한다."),
    "en": dict(domain="{} ranges from 0 to 10.", yes="If x is less than 5, return true.",
               no="If x is greater than 5, return false.", conflict="If x is at least 3, return false.",
               fallback="Otherwise, return false.",
               ordering="If x is greater than 0 and x is less than y, return true.\n"
                        "If y is less than z and z is less than 10, return false.",
               unclear="Usually allow it.")
}


def trial(tools, language, case):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        words = ORIGINALS[language]
        names = list("xyz" if case == "ordering" else "x")
        lines = [words["domain"].format(n) for n in names]
        keys = {"clean": ["yes", "fallback"], "conflict": ["yes", "conflict", "fallback"],
                "ordering": ["ordering", "fallback"], "gap": ["yes", "no"],
                "unclear": ["yes", "fallback", "unclear"]}[case]
        (root / "rules.txt").write_text("\n".join(lines + [words[k] for k in keys]), encoding="utf8")
        spec = dict(requirement_text=dict(path="rules.txt", arguments=names),
                    strengthen=dict(parameters=["int"]*len(names), returns="bool"))
        (root / "spec.json").write_text(json.dumps({"A": spec}), encoding="utf8")
        run = subprocess.run([sys.executable, "-X", "utf8", "-B", tools / "requirement_text.py", "spec.json", "A", "--extract"],
                             cwd=root, capture_output=True, timeout=20)
        assert run.returncode in (0, 1), run.stderr
        row = json.loads(run.stdout)
        if not run.returncode:
            assert row["status"] == "draft"
            return "ready"
        assert row["status"] == "blocked" and row["issues"]
        return row["issues"][0].get("kind", "blocked")


class ReadinessBenchmark(unittest.TestCase):
    def test_preflight(self):
        for language in ORIGINALS:
            for case, verdict in CASES.items():
                with self.subTest(language=language, case=case):
                    self.assertEqual(trial(Path(__file__).resolve().parents[1]/"tools", language, case), verdict)
