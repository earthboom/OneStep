"""Exercise mutation plans, trusted reports and downstream readiness."""
import hashlib
import json
import os
import shutil
import unittest

import mutation_evidence as mutation
import test_execution_coverage as py
import test_compiled_execution as windows
from test_managed_evidence import CSC, HOST, LIB


class MutationChecks(unittest.TestCase):
    def setUp(self):
        self.h = py.ChangedExecution()
        self.h.setUp()
        self.addCleanup(self.h.doCleanups)
        self.h.specs["A"]["mutations"] = ["app.py"]

    def prepare(self, old, new, caller):
        h = self.h
        h.write("app.py", old)
        h.write("test.py", "import app,sys\n" + caller + "\nprint('ok')\n")
        h.git("commit", "-qam", "baseline")
        h.write("app.py", new)

    def capture(self, key="A", prior=(), extra=(), code=0):
        h = self.h
        out = h.out / (key + ".json")
        r = h.call("run", key, "--out", out, "--mutate", "app.py", *extra, *prior, "--",
                   *h.specs[key]["run"], code=code)
        if code == 2:
            return r
        return ("--results", out, "--trusted", r["sha256"])

    def test_plan_and_exact_replay_authorization(self):
        h = self.h
        plan = h.call("check", "--plan", "--require-mutations")
        self.assertEqual(plan["mutation_testing"]["total"], 2)
        self.assertEqual(plan["level"], "expanded")
        self.assertIn(b"--mutate", h.run_case(code=2))
        h.specs["A"]["mutations"] = ["test.py"]
        h.call("check", "--plan", code=2)
        del h.specs["A"]["mutations"]
        self.assertIn("A", h.call("check", "--plan", "--require-mutations", code=1)["gaps"])
        self.capture(code=2)

    def test_no_candidates_is_not_success(self):
        self.h.write("app.py", py.OLD + "# no change\n")
        self.assertIn(b"No eligible", self.h.call("check", "--plan", code=2))

    def test_stable_assertion_and_original_preserved(self):
        self.prepare("def rate(): return 1\n", "def rate(): return 2\n", "assert app.rate() == 2")
        h = self.h
        original = (h.root / "app.py").read_bytes()
        pin = self.capture()
        report = h.call("check", *pin, "--require-mutations")["mutation_testing"]
        self.assertEqual((report["score"], report["killed"]), (100, 1))
        self.assertEqual(report["mutants"][0]["checks"]["A"]["reason"], "assertion")
        self.assertEqual((h.root / "app.py").read_bytes(), original)
        self.assertEqual(sorted(p.name for p in h.root.iterdir()), [".git", "app.py", "spec.json", "test.py"])

    def test_complete_coverage_can_hide_survivor_and_block_prerequisite(self):
        h = self.h
        h.specs["B"] = h.spec("both", depends_on=["A"])
        pin = self.capture()
        a = h.call("check", *pin, "--plan", code=1)
        self.assertEqual(a["mutation_testing"]["survived"], 1)
        self.assertEqual(a["mutation_testing"]["score"], 50)
        self.assertEqual(a["recovery"]["A"]["action"], "extend_tests")
        self.assertFalse(h.call("check", *pin, "--before", "B", code=1)["ready"])
        h.run_case("B", pin, code=2)

    def test_second_caller_kills_survivor(self):
        self.prepare("def rate(): return 1\n", "def rate(): return 2\n",
                     "v = app.rate()\nif sys.argv[1] == 'verify': assert v == 2")
        h = self.h
        h.specs["B"] = h.spec("verify", mutations=["app.py"])
        pin = self.capture("B", self.capture())
        a = h.call("check", *pin)["mutation_testing"]
        self.assertEqual((a["total"], a["killed"]), (1, 1))
        self.assertEqual(a["mutants"][0]["checks"]["A"]["status"], "survived")

    def test_all_operator_types_changed_one_at_a_time(self):
        old = "def compute(a,b):\n    pass\n"
        new = ("def compute(a,b):\n    if a and b:\n        log.append(7)\n        return 2\n"
               "    raise ValueError()\nlog=[]\n")
        self.prepare(old, new, "assert app.compute(True,True)==2\nassert app.log==[7]\n"
                     "for args in ((True,False),(False,True)):\n    try:\n        app.compute(*args)\n"
                     "    except ValueError:\n        pass\n    else:\n        assert False")
        a = self.h.call("check", *self.capture())["mutation_testing"]
        self.assertEqual({m["kind"] for m in a["mutants"]}, {"logic", "raise", "call", "return"})
        self.assertEqual(a["killed"], 4)

    def test_handler_body_is_checked(self):
        current = "def f():\n    try: int('bad')\n    except ValueError: return 7\n"
        self.prepare(current.replace("return 7", "pass"), current, "assert app.f()==7")
        data = self.h.call("check", *self.capture())["mutation_testing"]
        self.assertEqual({m["kind"] for m in data["mutants"]}, {"handler", "return"})
        self.assertEqual(data["killed"], 2)

    def test_crash_not_a_kill(self):
        self.prepare("def rate(): return 1\n", "def rate(): return 2\n", "x=10 // app.rate()")
        result = self.h.call("check", *self.capture(), code=1)["mutation_testing"]
        self.assertEqual(result["inconclusive"], 1)
        self.assertIsNone(result["score"])

    def test_timeout_not_a_kill(self):
        self.prepare("def rate(): return 1\n", "def rate(): return 2\n",
                     "import time\nif app.rate()==0: time.sleep(9)")
        pin = self.capture(extra=("--timeout", "2"))
        a = self.h.call("check", *pin, code=1)["mutation_testing"]
        self.assertEqual(a["mutants"][0]["checks"]["A"]["reason"], "timeout")
        self.assertIsNone(a["score"])

    def test_failed_normal_run_skips_mutation(self):
        self.h.specs["A"]["expected"] = "different"
        pin = self.capture(code=1)
        self.assertNotIn("mutation_testing", json.loads(pin[1].read_bytes())["A"]["execution"])
        self.h.call("check", *pin, code=1)

    def test_missing_altered_replayed_and_stale(self):
        self.prepare("def rate(): return 1\n", "def rate(): return 2\n", "assert app.rate()==2")
        pin = self.capture()
        original = pin[1].read_bytes()
        for action in ("delete", "drop", "repeat", "alter"):
            rows = json.loads(original)
            rec = rows["A"]["execution"]
            data = rec["mutation_testing"]
            if action == "delete":
                del rec["mutation_testing"]
            elif action == "drop":
                data["trials"].clear()
            elif action == "repeat":
                data["trials"][0][1] = data["trials"][0][0]
                data["binding"] = mutation.seal(rec, data)
            else:
                data["trials"][0][0]["result"] = "match"
            raw = json.dumps(rows).encode()
            pin[1].write_bytes(raw)
            bad = self.h.call("check", *pin[:-1], hashlib.sha256(raw).hexdigest(), code=1)
            self.assertIn("A", bad["issues"])
        pin[1].write_bytes(original)
        self.h.write("app.py", "def rate(): return 3\n")
        self.h.call("check", *pin, code=1)

    def test_changed_lines_unicode_and_comments(self):
        old = 'def f(n):\n    return 2\n'
        raw = 'def f(n):\r\n    이름 = "a <= b" # and\r\n    if 이름 and n >= 1: pass\r\n    return 2\r\n'.encode("utf-8-sig")
        sites = mutation.candidates(old, raw, ".py")
        self.assertEqual([s["kind"] for s in sites], ["logic", "comparison"])
        self.assertEqual(mutation.apply(raw, sites[1]), raw.replace(b">=", b">"))
        self.assertEqual(mutation.candidates("", b'// return 0;\nconst char* s = "x && y";\n', ".cpp"), [])

    def test_no_implicit_truncation(self):
        with self.assertRaisesRegex(ValueError, "Too many"):
            mutation.candidates("", b"log()\n" * (mutation.LIMIT + 1), ".py")


@unittest.skipUnless(os.name == "nt" and CSC.is_file(), "Needs Windows C# compiler")
class CompiledMutation(unittest.TestCase):
    def setUp(self):
        self.h = windows.CompiledTests()
        self.h.setUp()
        self.addCleanup(self.h.doCleanups)

    def test_rejected_build_cannot_inflate_score(self):
        h = self.h
        source = "class App {\n static bool F(bool b) {\n return b;\n }\n static void Main(){System.Console.Write(F(true));}\n}"
        spec = dict(source="contract", check="display", expected="True", targets=["a.cs"],
                    build=["csc.exe", "a.cs"], run=["app.exe"], mutations=["a.cs"])
        h.prepare({"a.cs": source.replace("return b;", "return false;")}, {"a.cs": source}, spec)
        pin = h.capture("--build", CSC, "a.cs", "--mutate", "a.cs")
        a = h.call("check", *pin, code=1)["mutation_testing"]
        self.assertEqual(a["mutants"][0]["checks"]["R"]["reason"], "invalid")
        self.assertIsNone(a["score"])

    def test_managed_dll(self):
        h = self.h
        spec = dict(source="contract", check="double", expected="42", targets=["host.cs","math.cs"],
                    build=["csc.exe","host.cs"], run=["host.exe"], mutations=["math.cs"],
                    modules={"math.dll":dict(sources=["math.cs"],functions=["Demo.Maths.Double(System.Int32)"])})
        h.prepare({"host.cs":HOST,"math.cs": LIB.replace("return result;", "return 1;")},{"math.cs":LIB},spec)
        pin = h.capture("--build", CSC, "host.cs", "--module", "math.dll", "math.cs", "--mutate", "math.cs")
        self.assertEqual(h.call("check", *pin)["mutation_testing"]["killed"], 1)

    @unittest.skipUnless(shutil.which("dotnet.exe"), "Needs SDK")
    def test_sdk(self):
        h = self.h
        sdk = shutil.which("dotnet.exe")
        source = "class App {\n static int F() {\n return 2;\n }\n static void Main(){System.Console.Write(F());}\n}"
        spec = dict(source="contract", check="display", expected="2", targets=["a.cs"], framework=h.framework(sdk),
                    build=["dotnet.exe", "a.cs"], run=["app.exe"], mutations=["a.cs"])
        h.prepare({"a.cs": source.replace("return 2;", "return 1;")}, {"a.cs": source}, spec)
        pin = h.capture("--build", sdk, "a.cs", "--mutate", "a.cs")
        self.assertEqual(h.call("check", *pin)["mutation_testing"]["score"], 100)
