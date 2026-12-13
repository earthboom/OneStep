"""Cross-check real branch hits, input values and independently specified decisions."""
import hashlib
import json
import os
import shutil
import unittest

import test_execution_coverage as py
import test_compiled_execution as windows
from test_module_evidence import CL
from test_managed_evidence import CSC


def case(value, outcome, name="app.py", line=2):
    return dict(file=name, line=line, value=value, outcome=outcome)


class Boundaries(unittest.TestCase):
    def setUp(self):
        self.h = py.ChangedExecution()
        self.h.setUp()
        self.addCleanup(self.h.doCleanups)

    def test_equal_is_not_inferred_from_two_sides_or_claimed_output(self):
        h = self.h
        h.write("test.py", "import app\napp.rate(-1)\napp.rate(1)\nprint('ok')\n")
        h.specs["next"] = h.spec("both", depends_on=["A"])
        pin = h.run_case()
        report = h.call("check", *pin, code=1)
        item = report["execution_coverage"]["files"][0]
        self.assertEqual(len(item["missing"]), 1)
        self.assertTrue(item["missing"][0][1].endswith(":0:false"))
        self.assertFalse(h.call("check", *pin, "--before", "next", code=1)["ready"])
        self.assertEqual(report["recovery"]["A"]["action"], "extend_tests")

    def test_three_checks_with_independent_expectations(self):
        h = self.h
        h.write("test.py", "import sys,app\nprint(app.rate(int(sys.argv[1])))\n")
        h.specs = {str(i): dict(h.spec(str(i), boundary_cases=[case(i, i < 0)]), expected=str(max(0, i)))
                   for i in (-1, 0, 1)}
        pin = ()
        for key in h.specs:
            pin = h.run_case(key, pin)
        item = h.call("check", *pin)["execution_coverage"]["files"][0]
        self.assertEqual(item["conditions"][0]["threshold"], 0)
        self.assertEqual({row["point"].split(":")[-2]: row["checks"] for row in item["observed"]
                          if row["point"].startswith("boundary:")}, {k: [k] for k in h.specs})

    def test_wrong_inclusive_operator_even_when_output_is_identical(self):
        h = self.h
        h.write("app.py", py.NEW.replace("< 0", "<= 0"))
        h.specs["A"]["boundary_cases"] = [case(0, False)]
        pin = h.run_case(code=1)
        self.assertIn("Required boundary outcome missing", h.call("check", *pin, code=1)["issues"]["A"])

    def test_failed_output_cannot_supply_equal_case(self):
        h = self.h
        h.write("test.py", "import sys, app\nfor n in sys.argv[1:]: app.rate(int(n))\nprint('ok')\n")
        h.specs["A"]["run"] = ["test.py", "-1", "1"]
        h.specs["B"] = dict(h.spec("0"), expected="not ok")
        pin = h.run_case("B", h.run_case(), code=1)
        report = h.call("check", *pin, code=1)
        self.assertTrue(any(k.endswith(":0:false") for _, k in report["execution_coverage"]["files"][0]["missing"]))

    def test_invalid_or_duplicate_cases_rejected_before_run(self):
        h = self.h
        for cases in ([case(True, True)], [case(4, False)], [case(0, False)]*2, [case(0, 0)], []):
            h.specs["A"]["boundary_cases"] = cases
            h.call("check", "--plan", code=2)

    def test_short_circuit_and_reversed_negative_thresholds(self):
        h = self.h
        h.write("app.py", "def rate(n):\n    if -5 > n or n >= 2: return 0\n    return 1\n")
        h.write("test.py", "import app\nassert [app.rate(n) for n in [-6,-5,-4,1,2,3]]==[0,1,1,1,0,0]\nprint('ok')\n")
        report = h.call("check", *h.run_case())
        item = report["execution_coverage"]["files"][0]
        self.assertEqual([t["threshold"] for t in item["conditions"]], [-5, 2])

    def test_equal_looking_non_integer_and_forged_hits(self):
        h = self.h
        h.write("test.py", "import app\napp.rate(-1)\napp.rate(False)\napp.rate(0.0)\napp.rate(1)\nprint('ok')\n")
        pin = h.run_case()
        missed = h.call("check", *pin, code=1)["execution_coverage"]["files"][0]["missing"]
        self.assertEqual(len(missed), 1)
        rows = json.loads(pin[1].read_bytes())
        rows["A"]["execution"]["trace"]["hits"]["app.py"].extend(missed)
        raw = json.dumps(rows).encode()
        pin[1].write_bytes(raw)
        audit = h.call("check", *pin[:-1], hashlib.sha256(raw).hexdigest(), code=1)
        self.assertIn("trace", audit["issues"]["A"])

    def test_unmeasured_float_threshold(self):
        h = self.h
        h.write("app.py", py.NEW.replace("< 0", "< 0.5"))
        plan = h.call("check", "--plan", "--require-execution-coverage", code=1)
        self.assertEqual(plan["execution_coverage"]["unmeasured"][0]["lines"], [2])


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Requires Windows developer tools")
class CompiledBoundaries(unittest.TestCase):
    def setUp(self):
        self.h = windows.CompiledTests()
        self.h.setUp()
        self.addCleanup(self.h.doCleanups)

    def exercise(self, tool, miss=False):
        h = self.h
        cpp = tool == CL
        name = "price.cpp" if cpp else "price.cs"
        body = "static int Price(int n) {\n    if (-3 >= n)\n        return 1;\n    return 0;\n}\n"
        args = [-4, -2] if miss else [-4, -3, -2]
        if cpp:
            source = "#include <stdio.h>\n" + body + "int main() {" + "".join(
                f'printf("%d",Price({n}));' for n in args) + "}\n"
        else:
            source = "class Host {\n" + body + "static void Main() {" + "".join(
                f"System.Console.Write(Price({n}));" for n in args) + "}}\n"
        spec = dict(source="contract", check="inclusive", expected="10" if miss else "110",
                    targets=[name], build=["cl.exe" if cpp else "csc.exe", name], run=["host.exe"])
        if not miss:
            spec["boundary_cases"] = [case(-3, True, name, 3)]
        if tool == shutil.which("dotnet.exe"):
            spec.update(framework=h.framework(tool), build=["dotnet.exe", name])
        h.prepare({name: source.replace("-3 >= n", "-5 >= n")}, {name: source}, spec)
        before = (h.root / name).read_bytes()
        pin = h.capture("--build", tool, name)
        self.assertEqual((h.root / name).read_bytes(), before)
        inputs = h.record["inputs"]["trace"]["files"][name]
        self.assertNotEqual(inputs["compiled_sha256"], inputs["sha256"])
        audit = h.call("check", *pin, "--require-execution-coverage", code=int(miss))
        item = audit["execution_coverage"]["files"][0]
        self.assertFalse(item["unmapped"])
        self.assertEqual(len(item["missing"]), int(miss))
        if miss:
            self.assertTrue(item["missing"][0][1].endswith(":-3:true"))
        else:
            again = h.capture(*pin, "--reuse-build", name="again")
            self.assertTrue(h.call("check", *again)["complete"])

    def test_managed_library_and_flag(self):
        h = self.h
        body = windows.LIB.replace("int result = n * 2;", """bool enabled = n < 0;
            if (enabled) n = -n;
            if (n < 21) n = 21;
            int result = n * 2;""")
        previous = body.replace("if (enabled)", "if (!enabled)").replace("n < 21", "n < 20")
        spec = dict(source="contract", check="double", expected="42", targets=["host.cs", "math.cs"],
                    build=["csc.exe", "host.cs"], run=["host.exe"],
                    modules={"math.dll": dict(sources=["math.cs"], functions=["Demo.Maths.Double(System.Int32)"])})
        h.prepare({"host.cs": windows.HOST, "math.cs": previous}, {"math.cs": body}, spec)
        pin = h.capture("--build", CSC, "host.cs", "--module", "math.dll", "math.cs")
        item = h.call("check", *pin, code=1)["execution_coverage"]["files"][0]
        self.assertEqual({t["operator"] for t in item["conditions"]}, {"bool", "<"})
        self.assertTrue(any(k.startswith("decision:5:") for scope, k in item["missing"] if scope == "math.dll"))
        self.assertTrue(any(row["point"].endswith(":21:false") for row in item["observed"]))

    def test_csharp(self):
        self.exercise(CSC)

    def test_missing_equal(self):
        self.exercise(CSC, True)

    @unittest.skipUnless(CL and os.environ.get("INCLUDE"), "Needs MSVC")
    def test_cpp(self):
        self.exercise(CL)

    @unittest.skipUnless(shutil.which("dotnet.exe"), "Needs .NET SDK")
    def test_sdk(self):
        self.exercise(shutil.which("dotnet.exe"))
