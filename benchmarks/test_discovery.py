"""Exercise omission detection with the same manifest and additional files on each ZIP."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


POLICY = "Count ranges from 0 to 20.\nIf Count is less than 10, return true.\nOtherwise, return false."
CASES = {
    "equivalent": ({"unlinked.txt": POLICY}, {"requirement"}),
    "conflict": ({"missing.txt": POLICY.replace("10", "11")}, {"requirement"}),
    "orphan": ({"policy2.md": "- 회원이 참이면 허용한다."}, {"unassigned"}),
    "implementation": ({"price.py": "def rate(count):\n    return count < 10"}, {"implementation"}),
    "indirect": ({"adapter.py": "from limit import allow", "test_limit.py": "import adapter"},
                 {"input", "consumer", "dependency"}),
    "include": ({"test.cpp": '#include "limit.h"'}, {"dependency"}),
    "type": ({"Test.cs": "class Test { Limit x; }"}, {"dependency"}),
    "markdown": ({"guide.md": "[policy](policy.txt)"}, {"dependency"}),
    "known": ({"test_limit.py": "from limit import allow"}, set()),
    "unrelated": ({"other.py": "def retry(retries):\n    return retries < 10"}, set()),
    "noise": ({"other.py": "# from limit import allow", "Other.cs": 'class Demo { string s = "Limit"; }'}, set())
}


def trial(tools, previous=False):
    rows = {}
    for case, (changes, expected) in CASES.items():
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = dict(policy=dict(requirement_text=dict(path="policy.txt", arguments=["Count"]),
                                    strengthen=dict(parameters=["int"], returns="bool"),
                                    targets=["limit.py", "limit.h", "Limit.cs"]),
                        downstream=dict(targets=["test_limit.py", "test.cpp", "Test.cs", "guide.md"]))
            if case == "known":
                spec["downstream"]["depends_on"] = ["policy"]
            files = {"review.json": json.dumps(spec), "policy.txt": POLICY, "limit.py": "def allow(n): return n < 10",
                     "limit.h": "#pragma once", "Limit.cs": "class Limit {}", "test_limit.py": "",
                     "test.cpp": "", "Test.cs": "", "guide.md": ""}
            for name, body in {**files, **changes}.items():
                (root/name).write_text(body, encoding="utf8")
            p = subprocess.run([sys.executable, "-B", tools/"requirement_impact.py", "review.json",
                                *([] if previous else ["--discover"])], cwd=root, capture_output=True, timeout=30)
            assert p.returncode == (0 if previous else int(bool(expected))), (case, p.stderr, p.stdout[:500])
            result = json.loads(p.stdout)
            if previous:
                assert result["ready"] and "discovery" not in result
                rows[case] = "not_scanned"
                continue
            scan = result["discovery"]
            assert scan["complete"] and not scan["gaps"]
            assert {c["kind"] for c in scan["candidates"]} == expected
            assert len(scan["candidates"]) == len(expected)
            if case == "conflict":
                assert scan["candidates"][0]["witness"]["arguments"] == [10]
            if "dependency" in expected:
                edge, = [c for c in scan["candidates"] if c["kind"] == "dependency"]
                assert (edge["depends_on"], edge["check"]) == ("policy", "downstream")
            rows[case] = sorted(expected)
    return rows


class DiscoveryBenchmark(unittest.TestCase):
    def test_discovery(self):
        trial(Path(__file__).resolve().parents[1]/"tools")
