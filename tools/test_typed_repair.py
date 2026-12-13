"""Typed regression generation through the public mutation runner and auditor."""
import json
import os
from pathlib import Path
import shutil
import unittest

import mutation_evidence as mutation
import test_mutation_evidence as original
from test_compiled_execution import CL, CSC


TEXT = '한글 🐾 "test"\\\n\0"); throw; //'
WORDS = [TEXT, "", "end"]
PARAMETERS = ["int", "string[]", "int[]", "double[]", "bool[]"]
ARGS = [10, WORDS, [-(2**31), 2**31-1], [-1.75], [True, False]]


def rule(caller="test.py", function="app.rate"):
    return dict(source="catalog rule", caller=caller, function=function, parameters=PARAMETERS,
                returns="string[]", cases=[[ARGS, []], [[9, *ARGS[1:]], WORDS]])


class TypedTests(unittest.TestCase):
    def setUp(self):
        self.runner = original.MutationChecks()
        self.runner.setUp()
        self.addCleanup(self.runner.doCleanups)
        self.h = self.runner.h
        self.spec = self.h.specs["A"]
        self.out = self.h.out / "regression.py"

    def capture(self, contract, source, calls):
        self.spec["strengthen"] = contract
        self.runner.prepare(source.replace("< 10", "< 8"), source, calls)
        return self.runner.capture(extra=("--strengthen", self.out))

    def test_array_witness_and_tampered_type(self):
        body = "def rate(n, words, a, d, flags):\n    if n < 10:\n        return words\n    return []\n"
        pin = self.capture(rule(), body, "[app.rate(x, [], [], [], []) for x in (9,10,11)]")
        item = self.h.call("check", *pin)["mutation_testing"]["mutants"][0]
        self.assertEqual(item["checks"]["A"]["witnesses"], [ARGS])
        self.assertTrue(self.out.read_bytes().isascii())
        rows = json.loads(pin[1].read_bytes())
        record = rows["A"]["execution"]
        data = record["mutation_testing"]
        data["repair"]["cases"][0][0][-1][0] = 1  # Equal to True under ordinary Python list equality.
        data["binding"] = mutation.seal(record, data)
        raw = json.dumps(rows).encode()
        pin[1].write_bytes(raw)
        rejected = self.h.call("check", *pin[:-1], mutation.digest(raw), code=1)
        self.assertIn("A", rejected["issues"])

    def test_same_type_argument_order_and_double(self):
        body = "def rate(n, a, b):\n    if n < 10:\n        return a - b\n    return 0.0\n"
        cases = [[[10, 1.5, 2.5], 0.0], [[9, 1.5, 2.5], -1.0], [[9, 2.5, 1.5], 1.0]]
        spec = dict(rule(), parameters=["int", "double", "double"], returns="double", cases=cases)
        pin = self.capture(spec, body, "[app.rate(x, 1.5, 1.5) for x in (9,10,11)]")
        item = self.h.call("check", *pin)["mutation_testing"]["mutants"][0]
        self.assertEqual(item["checks"]["A"]["witnesses"], [[10, 1.5, 2.5]])

    def test_wrong_runtime_element_type_blocks(self):
        body = "def rate(n):\n    if n < 10:\n        return [False]\n    return [1]\n"
        contract = dict(rule(), parameters=["int"], returns="bool[]", cases=[[[10], [True]]])
        pin = self.capture(contract, body, "[app.rate(x) for x in (9,10,11)]")
        audit = self.h.call("check", *pin, code=1)
        self.assertEqual(audit["mutation_testing"]["inconclusive"], 1)
        self.assertFalse(self.out.exists())

    def test_bad_contracts_rejected_before_run(self):
        base = dict(rule(), parameters=["int", "bool"], returns="string", cases=[[[1, True], "a"]])
        for change in (dict(parameters=[]), dict(returns="object"), dict(ranges=[[1, 1, 2]]),
                       dict(cases=[]), dict(cases=[[[1], "a"]]), dict(cases=[[[1, True], 1]]),
                       dict(cases=[[[1, True], "a"], [[1, True], "b"]]), dict(cases=[[[True, 1], "a"]]),
                       dict(cases=[[[2**31, True], "a"]]), dict(parameters=["string[][]", "bool"]),
                       dict(parameters=["int"]*9), dict(cases=[[[0, False], "\ud800"]]),
                       dict(parameters=["double", "bool"], cases=[[[float("inf"), True], "a"]]),
                       dict(parameters=["double", "bool"], cases=[[[float("nan"), True], "a"]])):
            with self.subTest(change=change):
                self.spec["strengthen"] = dict(base, **change)
                with self.assertRaises(ValueError):
                    mutation.repair.validate(self.spec)
        self.spec["strengthen"] = dict(base, cases=[[[1, 1], "a"]])
        self.assertIn(b"Wrong type", self.h.call("check", "--plan", code=2))

    def test_empty_vectors_and_limits(self):
        self.spec["strengthen"] = dict(rule(), cases=[[[0, [], [], [], []], []]])
        mutation.repair.validate(self.spec)
        for kind, value in (("int[]", [0]*65), ("bool", 1), ("string", "x"*1025),
                            ("double", 2), ("int", 2.0), ("string[]", [None])):
            self.assertFalse(mutation.repair.valid_value(kind, value))


@unittest.skipUnless(os.name == "nt", "Windows integration")
class CompiledTypedTests(unittest.TestCase):
    def exercise(self, tool, cpp=False):
        h = original.windows.CompiledTests()
        h.setUp()
        self.addCleanup(h.doCleanups)
        if cpp:
            main, name, fn = "host.cpp", "rate.cpp", "rate"
            decl = ("#include <vector>\n#include <string>\nusing namespace std;\n"
                    "vector<string> rate(int n, vector<string> w, vector<int> a, vector<double> d, vector<bool> b)")
            caller = decl + ";\n#include <cstdio>\nint main(){for(int n=9;n<12;n++) rate(n,{},{},{},{});printf(\"ok\");}"
            # Check bytes independently of the generator's encoding of the expected array.
            raw = ", ".join(map(str, TEXT.encode("utf8")))
            body = (decl + " {\n    unsigned char bytes[] = {" + raw + "};\n"
                    "    if (!w.empty() && (w[0] != string((char*)bytes, sizeof(bytes)) || a[0] != (-2147483647-1)"
                    " || a[1] != 2147483647 || d[0] != -1.75 || !b[0] || b[1])) throw 1;\n"
                    "    if (n < 10)\n        return w;\n    return {};\n}")
        else:
            main, name, fn = "host.cs", "rate.cs", "Policy.Rate"
            caller = ('class App {static void Main(){for(int n=9;n<12;n++) Policy.Rate(n,new string[0],'
                      'new int[0],new double[0],new bool[0]);System.Console.Write("ok");}}')
            raw = ", ".join(map(str, TEXT.encode("utf8")))
            body = ("class Policy {\n public static string[] Rate(int n, string[] w, int[] a, double[] d, bool[] b) {"
                    "\n    byte[] bytes = {" + raw + "};\n"
                    "    if (w.Length > 0 && (w[0] != System.Text.Encoding.UTF8.GetString(bytes) || a[0] != int.MinValue"
                    " || a[1] != int.MaxValue || d[0] != -1.75 || !b[0] || b[1])) throw new System.Exception();"
                    "\n    if (n < 10)\n        return w;\n    return new string[0];\n} }")
        spec = dict(source="catalog", check="labels", expected="ok", targets=[main, name], run=["app.exe"],
                    build=[tool.name.lower(), main, name], mutations=[name], strengthen=rule(main, fn))
        if tool.name.lower() == "dotnet.exe":
            spec["framework"] = h.framework(tool)
        h.prepare({main: caller, name: body.replace("< 10", "< 8")}, {name: body}, spec)
        path = h.root.parent / ("regression.cpp" if cpp else "regression.cs")
        pin = h.capture("--build", tool, main, name, "--mutate", name, "--strengthen", path)
        item = h.call("check", *pin)["mutation_testing"]["mutants"][0]
        self.assertEqual(item["checks"]["R"]["witnesses"], [ARGS])
        self.assertTrue(path.read_bytes().isascii())

    @unittest.skipUnless(CL, "Needs MSVC")
    def test_msvc(self):
        self.exercise(Path(CL), True)

    @unittest.skipUnless(CSC.is_file(), "Needs Framework")
    def test_framework(self):
        self.exercise(CSC)

    @unittest.skipUnless(shutil.which("dotnet.exe"), "Needs SDK")
    def test_sdk(self):
        self.exercise(Path(shutil.which("dotnet.exe")))
