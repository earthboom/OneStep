"""Replay equally covered tests with a complete or deliberately incomplete price contract."""
import json
from pathlib import Path
import tempfile
import unittest

from test_compiled_coverage import CL, CSC, TOOLS, initialize, invoke

CASES = ("weak", "gap", "strong")


def trial(tools, lang, case, enable=True):
    with tempfile.TemporaryDirectory(prefix="repair ") as tmp:
        root = Path(tmp).resolve() / "repo"
        root.mkdir()
        strong = case == "strong"
        name, main = "price." + lang, "caller." + lang
        args = []
        if lang == "py":
            body = "def price(n):\n    if n < 10:\n        return 1\n    return 0\n"
            caller = "import price\nv=[price.price(n) for n in (9,10,11)]\n"
            caller += "print(*v,sep='')\n" if strong else "print('100')\n"
            spec, function = dict(run=[main]), "price.price"
        else:
            cpp = lang == "cpp"
            tool = CL if cpp else CSC
            body = "    if (n < 10)\n        return 1;\n    return 0;\n"
            if cpp:
                function = "price"
                body = "int price(int n) {\n" + body + "}\n"
                caller = "#include <stdio.h>\nint price(int);\nint main(){int a=price(9),b=price(10),c=price(11);"
                caller += 'printf("%d%d%d",a,b,c);}' if strong else 'printf("100");}'
            else:
                function = "Policy.Price"
                body = "class Policy {\n public static int Price(int n) {\n" + body + "} }\n"
                caller = "class Host {static void Main(){int a=Policy.Price(9),b=Policy.Price(10),c=Policy.Price(11);"
                caller += 'System.Console.Write("{0}{1}{2}",a,b,c);}}' if strong else 'System.Console.Write("100");}}'
            spec = dict(run=["app.exe"], build=[Path(tool).name.lower(), main, name])
            args += ["--build", tool, main, name]
        initialize(root, {main: caller, name: body.replace("< 10", "< 8")})
        (root / name).write_text(body, encoding="utf8")
        spec.update(source="price", check="price contract", expected="100", targets=[main,name], mutations=[name])
        args += ["--mutate", name]
        test = root.parent / ("regression." + lang)
        if enable:
            spec["strengthen"] = dict(source="Price rules section 2", caller=main, function=function,
                                      ranges=[[0,9,1],[11 if case == "gap" else 10,20,0]])
            args += ["--strengthen", test]
        (root / "spec.json").write_text(json.dumps({"T": spec}))
        out = root.parent / "report.json"
        r = invoke(root, tools, "run", "T", "--out", out, *args, "--", *spec["run"])
        a = invoke(root, tools, "check", "--results", out, "--trusted", r["sha256"],
                   "--require-execution-coverage", "--require-mutations")
        assert a["execution_coverage"]["status"] == "covered" and r["status"] == "PASS", a
        assert (root / main).read_text(encoding="utf8") == caller
        assert (root / name).read_text(encoding="utf8") == body
        item = a["mutation_testing"]["mutants"][0]
        witness = item["checks"]["T"].get("witnesses", [])
        return dict(complete=a["complete"], generated=test.is_file(), status=item["status"], witnesses=witness)


class RepairBenchmark(unittest.TestCase):
    def test_python(self):
        for case in CASES:
            row = trial(TOOLS, "py", case)
            self.assertEqual(row["complete"], case != "gap")
            self.assertEqual(row["generated"], case == "weak")
            if case == "weak":
                self.assertEqual(row["witnesses"], [10])
