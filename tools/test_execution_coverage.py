"""Test real trace capture, union, audit integrity and prerequisite blocking."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import execution_coverage as coverage


TOOLS = Path(__file__).resolve().parent
OLD = "def rate(n):\n    return n\n"
NEW = "def rate(n):\n    if n < 0:\n        return 0\n    return n\n"
TEST = """import sys, app
if sys.argv[1] in ('low', 'both'):
    assert app.rate(-2) == 0
    assert app.rate(-1) == 0
if sys.argv[1] in ('high', 'both'):
    assert app.rate(5) == 5
    assert app.rate(0) == 0
    assert app.rate(1) == 1
print('ok')
"""


class ChangedExecution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="changed source ")
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.root = self.out / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.write("app.py", OLD)
        self.write("test.py", TEST)
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD")
        self.write("app.py", NEW)
        self.specs = {"A": self.spec("both")}

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "core.hooksPath=.none", "-c", "commit.gpgSign=false",
                                        "-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
                                        *args], cwd=self.root, stderr=subprocess.PIPE, timeout=15).decode().strip()

    def write(self, name, data):
        (self.root / name).write_text(data, encoding="utf8")

    def spec(self, case, **extras):
        return dict(source="bounds", check="check rate", expected="ok", targets=["app.py", "test.py"],
                    run=["test.py", case], **extras)

    def call(self, tool, *args, code=0):
        self.write("spec.json", json.dumps(self.specs))
        r = subprocess.run([sys.executable, "-B", TOOLS / (tool + "_evidence.py"), "spec.json", *args],
                           cwd=self.root, capture_output=True, timeout=30)
        self.assertEqual(r.returncode, code, (r.stderr, r.stdout))
        return r.stderr if code == 2 else json.loads(r.stdout)

    def run_case(self, key="A", prior=(), code=0):
        path = self.out / (key + ".json")
        run = self.call("run", key, "--out", path, *prior, "--", *self.specs[key]["run"], code=code)
        if code == 2:
            self.assertFalse(path.exists())
            return run
        return "--results", path, "--trusted", run["sha256"]

    def test_complementary_checks_and_prerequisite(self):
        self.specs["A"] = self.spec("low")
        self.specs["B"] = self.spec("high")
        self.specs["C"] = self.spec("both", depends_on=["A", "B"])
        low = self.run_case()
        plan = self.call("check", *low, "--plan", code=1)
        self.assertEqual(plan["recovery"]["A"]["action"], "extend_tests")
        self.assertEqual(plan["plan"]["C"]["action"], "wait")
        self.run_case("C", low, code=2)
        both = self.run_case("B", low)
        self.assertTrue(self.call("check", *both, "--before", "C")["ready"])
        result = self.call("check", *self.run_case("C", both), "--require-execution-coverage")
        file = result["execution_coverage"]["files"][0]
        self.assertEqual(file["required"], file["executed"])
        self.assertEqual(file["missing"], [])
        self.assertTrue(any(h["checks"] == ["A", "C"] for h in file["observed"]))
        self.assertTrue(any(h["checks"] == ["B", "C"] for h in file["observed"]))

    def test_incomplete_ancestor_blocks_even_with_passing_output(self):
        self.specs["A"] = self.spec("high")
        self.specs["B"] = self.spec("both", depends_on=["A"])
        result = self.run_case()
        self.assertFalse(self.call("check", *result, "--before", "B", code=1)["ready"])
        self.run_case("B", result, code=2)
        audit = self.call("check", *result, code=1)
        self.assertIn(["rate@1", "line:3"], audit["execution_coverage"]["files"][0]["missing"])

    def test_failed_run_cannot_fill_missing_lines(self):
        self.specs["A"] = self.spec("low")
        self.specs["B"] = self.spec("high")
        self.specs["B"]["expected"] = "different"
        result = self.run_case("B", self.run_case(), code=1)
        audit = self.call("check", *result, code=1)
        self.assertIn("not exercised", audit["issues"]["A"])
        self.assertIn("Unexpected stdout", audit["issues"]["B"])

    def test_trace_missing_swapped_or_out_of_range(self):
        pin = self.run_case()
        path = pin[1]
        original = path.read_bytes()
        self.assertTrue(self.call("check", *pin)["complete"])
        for mutation in ("missing", "swapped", "unknown", "empty", "duplicate"):
            rows = json.loads(original)
            record = rows["A"]["execution"]
            hits = record["trace"]["hits"]["app.py"]
            if mutation == "missing":
                del record["trace"]
            elif mutation == "swapped":
                record["id"] = "different"
            elif mutation == "unknown":
                hits.append(["rate@1", "line:999"])
            elif mutation == "empty":
                hits.clear()
            else:
                hits.append(hits[0])
            raw = json.dumps(rows).encode()
            path.write_bytes(raw)
            self.call("check", *pin, code=2)
            # Even a digest matching these bytes cannot rescue invalid trace content.
            result = self.call("check", *pin[:-1], hashlib.sha256(raw).hexdigest(), code=1)
            self.assertIn("A", result["issues"])

    def test_pinned_changes_and_stale_current_file(self):
        self.git("commit", "-qam", "edited")
        self.specs["A"]["base_commit"] = self.base
        pin = self.run_case()
        self.assertEqual(self.call("check", *pin)["execution_coverage"]["status"], "covered")
        self.write("app.py", NEW.replace("return 0", "return 1"))
        self.assertIn("stale", self.call("check", *pin, code=1)["issues"]["A"])

    def test_missing_trace_cannot_succeed(self):
        self.write("test.py", "import sys\nsys.settrace(None)\nprint('ok')")
        self.assertIn(b"trace", self.run_case(code=2))

    def test_review_only_and_unsupported_changes_are_visible(self):
        self.write("settings.sql", "SELECT 22;")
        self.specs["A"]["targets"].append("settings.sql")
        pin = self.run_case()
        self.assertEqual(self.call("check", *pin)["execution_coverage"]["status"], "unmeasured")
        self.assertFalse(self.call("check", *pin, "--require-execution-coverage", code=1)["complete"])
        del self.specs["A"]["run"]
        self.specs["A"]["proof"] = "proof.txt"
        self.assertIn("A", self.call("check", "--plan", "--require-execution-coverage", code=1)["gaps"])

    def test_same_line_conditional_requires_both_outcomes(self):
        self.write("app.py", "def rate(n): return n if n > 0 else 0\n")
        self.write("test.py", "import app\nassert app.rate(1) == 1\nprint('ok')\n")
        self.specs["A"] = self.spec("high")
        result = self.call("check", *self.run_case(), code=1)
        self.assertTrue(any(k.startswith("branch:") for _, k in result["execution_coverage"]["files"][0]["missing"]))

    def test_runtime_integer_loads_and_reversed_comparison(self):
        for expr, op, n in (("5 >= n", "<=", 5), ("n < 0", "<", 0), ("n > -2", ">", -2)):
            with self.subTest(expr=expr):
                current = f"def rate(n):\n    if {expr}: return 1\n    return 0\n"
                points = coverage.points(OLD, current)["rate@1"]
                site, rule = next(iter(points["conditions"].items()))
                self.assertTrue(site.startswith("2:"))
                self.assertEqual((rule["variable"], rule["operator"], rule["limit"]), ("n", op, n))

    def test_static_points_ignore_comments_and_preserve_nested_scope(self):
        self.assertIsNone(coverage.points(OLD, "# note\n" + OLD))
        self.assertIsNone(coverage.points(OLD, OLD.replace("    ", "  ")))
        required = coverage.points("", "class A:\n    def rate(self): return 1\n")
        self.assertTrue(any(k.endswith("rate@2") and v == "call" for k, v in coverage.locations(required)))

    def test_plan_describes_required_points_without_running(self):
        self.write("test.py", "raise RuntimeError('should not run')")
        plan = self.call("check", "--plan", "--require-execution-coverage")
        self.assertIn("changed Python execution points", plan["plan"]["A"]["checks"])
        required = plan["execution_coverage"]["files"][0]["points"]
        self.assertIn(["rate@1", "call"], required)
        self.assertIn(["rate@1", "line:3"], required)

    def test_distinct_baselines_cannot_lend_hits(self):
        self.specs["A"] = self.spec("high", base_commit=self.base)
        self.write("app.py", "def rate(n):\n    return 5\n")
        self.git("commit", "-qam", "second baseline")
        self.write("app.py", NEW)
        self.specs["B"] = self.spec("low")
        result = self.call("check", *self.run_case("B", self.run_case()), code=1)
        self.assertEqual(len(result["execution_coverage"]["files"]), 2)
        self.assertTrue(all(f["missing"] for f in result["execution_coverage"]["files"]))


if __name__ == "__main__":
    unittest.main()
