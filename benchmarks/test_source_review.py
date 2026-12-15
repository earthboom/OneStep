"""Compare CLI acceptance of internally valid tables with and without source review."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CASES = ("correct", "inclusive", "constraint", "exception", "redundant", "ambiguous")
ORIGINALS = {
    "ko": (["수량", "회원 여부", "요금", "등급"], """수량은 0부터 20까지다.
회원 여부는 참 또는 거짓이다.
요금은 1.5이다.
등급은 "guest" 또는 "VIP"이다.
회원 여부가 거짓이고 등급이 "VIP"이면 제외한다.
수량이 10 미만이고 회원 여부가 참이고 요금이 1.5이고 등급이 "VIP"이면 참을 반환한다.
그 외에는 거짓을 반환한다.""", "단, 수량이 5이면 거짓을 반환한다.", "대체로 허용한다."),
    "en": (["Quantity", "Member", "Fee", "Tier"], """Quantity ranges from 0 to 20.
Member is true or false.
Fee is 1.5.
Tier is "guest" or "VIP".
Exclude when Member is false and Tier is "VIP".
If Quantity is less than 10 and Member is true and Fee is 1.5 and Tier is "VIP", return true.
Otherwise, return false.""", "Except when Quantity is 5, return false.", "Usually allow it.")
}


def trial(tools, language, case):
    spec = json.loads((ROOT / "benchmarks/examples/member-prices.json").read_bytes())
    check = spec["prices"]
    names, source, exception, ambiguous = ORIGINALS[language]
    check["requirement_text"] = dict(path="policy.txt", arguments=names)
    table = check["strengthen"]["decision"]
    if case == "inclusive":
        table["rules"][0]["when"][0][1] = "<="
    elif case == "constraint":
        del table["exclude"]
    elif case == "exception":
        source += "\n" + exception
    elif case == "redundant":
        table["rules"][0]["when"].pop(2)
    elif case == "ambiguous":
        source += "\n" + ambiguous
    with tempfile.TemporaryDirectory(prefix="source review ") as folder:
        root = Path(folder)
        (root / "policy.txt").write_text(source, encoding="utf8")
        (root / "spec.json").write_text(json.dumps(spec), encoding="utf8")
        result = subprocess.run([sys.executable, "-B", tools / "requirement_cases.py", "spec.json", "prices"],
                                cwd=root, capture_output=True, timeout=30)
        if result.returncode == 0:
            data = json.loads(result.stdout)
            assert data["total"] >= 3
            return "matched" if data.get("source_review", {}).get("status") == "matched" else "unchecked"
        assert result.returncode == 2 and b"Source review blocked" in result.stderr, result.stderr
        return "blocked"


class SourceBenchmark(unittest.TestCase):
    def test_source_controls(self):
        for language in ORIGINALS:
            for case in CASES:
                with self.subTest(language=language, case=case):
                    self.assertEqual(trial(ROOT / "tools", language, case),
                                     "matched" if case == "correct" else "blocked")
