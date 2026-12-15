"""Run equally covered mixed-argument callers against a boundary mutation."""
import json
from pathlib import Path
import tempfile
import unittest

from test_compiled_coverage import CL, CSC, TOOLS, initialize, invoke

CASES = ("weak", "gap", "strong")
WITNESS = [10, True, 1.5, "VIP"]


def trial(tools, lang, case, enable=True, decision=None):
    with tempfile.TemporaryDirectory(prefix="typed repair ") as tmp:
        root = Path(tmp).resolve() / "repo"
        root.mkdir()
        strong = case == "strong"
        name, main = "price." + lang, "caller." + lang
        args = []
        if lang == "py":
            body = ('def price(n, member, fee, tag):\n    if n < 10:\n'
                    '        return member and fee == 1.5 and tag == "VIP"\n    return False\n')
            caller = 'import price\nv=[int(price.price(n,True,1.5,"VIP")) for n in (9,10,11)]\n'
            caller += "print(*v,sep='')\n" if strong else "print('100')\n"
            spec, function = dict(run=[main]), "price.price"
        else:
            cpp = lang == "cpp"
            tool = CL if cpp else CSC
            function = "price" if cpp else "Policy.Price"
            calls = ",".join(f'{function}({n},true,1.5,"VIP") ? 1 : 0' for n in (9, 10, 11))
            body = '    if (n < 10)\n        return member && fee == 1.5 && tag == "VIP";\n    return false;\n'
            if cpp:
                signature = "bool price(int n, bool member, double fee, std::string tag)"
                body = "#include <string>\n" + signature + " {\n" + body + "}\n"
                caller = "#include <string>\n#include <cstdio>\n" + signature + ";\nint main(){int v[]={" + calls + "};"
                caller += 'printf("%d%d%d",v[0],v[1],v[2]);}' if strong else 'printf("100");}'
            else:
                body = "class Policy {\n public static bool Price(int n, bool member, double fee, string tag) {\n" + body + "} }\n"
                caller = "class Host {static void Main(){int[] v={" + calls + "};"
                caller += 'System.Console.Write("{0}{1}{2}",v[0],v[1],v[2]);}}' if strong else 'System.Console.Write("100");}}'
            spec = dict(run=["app.exe"], build=[Path(tool).name.lower(), main, name])
            args += ["--build", tool, main, name]
        initialize(root, {main: caller, name: body.replace("< 10", "< 8")})
        (root / name).write_text(body, encoding="utf8")
        spec.update(source="price", check="price contract", expected="100", targets=[main, name], mutations=[name])
        args += ["--mutate", name]
        test = root.parent / ("regression." + lang)
        if enable:
            target = [10, True, 1.5, "guest"] if case == "gap" else WITNESS
            spec["strengthen"] = dict(source="Member prices", caller=main, function=function,
                                      parameters=["int", "bool", "double", "string"], returns="bool",
                                      cases=[[[9, True, 1.5, "VIP"], True], [target, False],
                                             [[11, True, 1.5, "VIP"], False]])
            if decision is not None:
                spec["strengthen"]["decision"] = decision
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
        result = dict(complete=a["complete"], generated=test.is_file(), status=item["status"], witnesses=witness)
        if decision is not None:
            result["generation"] = a["mutation_testing"]["case_generation"]["T"]
        return result


class TypedRepairBenchmark(unittest.TestCase):
    def test_python(self):
        for case in CASES:
            row = trial(TOOLS, "py", case)
            self.assertEqual(row["complete"], case != "gap")
            self.assertEqual(row["generated"], case == "weak")
            if case == "weak":
                self.assertEqual(row["witnesses"], [WITNESS])
