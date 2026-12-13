"""Compare two equally covered tests with different output checks."""
import json
from pathlib import Path
import tempfile
import unittest

from test_compiled_coverage import CL, CSC, TOOLS, initialize, invoke


def trial(tools, language, strong, enabled=True):
    with tempfile.TemporaryDirectory(prefix="mutation trial ") as tmp:
        root = Path(tmp) / "repo"
        root.mkdir()
        name = "price." + language
        args = []
        if language == "py":
            body = "def price(n):\n    if n < 10:\n        return 1\n    return 0\n"
            caller = "import price\nv=[price.price(n) for n in (9,10,11)]\n"
            caller += "print(*v,sep='')\n" if strong else "print('100')\n"
            spec = dict(run=["test.py"], targets=["test.py", name])
            files = {"test.py": caller}
        else:
            cpp = language == "cpp"
            compiler = CL if cpp else CSC
            body = "    if (n < 10)\n        return 1;\n    return 0;\n"
            if cpp:
                body = "int price(int n) {\n" + body + "}\n"
                caller = "#include <stdio.h>\nint price(int);\nint main(){int a=price(9),b=price(10),c=price(11);"
                caller += 'printf("%d%d%d",a,b,c);}' if strong else 'printf("100");}'
            else:
                body = "class Policy {\n public static int Price(int n) {\n" + body + "} }\n"
                caller = "class Host {static void Main(){int a=Policy.Price(9),b=Policy.Price(10),c=Policy.Price(11);"
                caller += 'System.Console.Write("{0}{1}{2}",a,b,c);}}' if strong else 'System.Console.Write("100");}}'
            main = "host." + language
            files = {main: caller}
            spec = dict(run=["app.exe"], targets=[main, name], build=[Path(compiler).name.lower(), main, name])
            args = ["--build", compiler, main, name]
        files[name] = body.replace("< 10", "< 8")
        initialize(root, files)
        (root / name).write_text(body, encoding="utf8")
        spec.update(source="price", check="price contract", expected="100")
        if enabled:
            spec["mutations"] = [name]
            args += ["--mutate", name]
        (root / "spec.json").write_text(json.dumps({"T": spec}))
        out = root.parent / "report.json"
        r = invoke(root, tools, "run", "T", "--out", out, *args, "--", *spec["run"])
        a = invoke(root, tools, "check", "--results", out, "--trusted", r["sha256"], "--require-execution-coverage")
        assert a["execution_coverage"]["status"] == "covered" and r["status"] == "PASS", a
        assert (root / name).read_text(encoding="utf8") == body
        return dict(expected=strong, complete=a["complete"], matched=strong == a["complete"],
                    mutation=a.get("mutation_testing", {}).get("status", "not-run"))


class MutationTest(unittest.TestCase):
    def test_equally_covered(self):
        for strong in (False, True):
            row = trial(TOOLS, "py", strong)
            self.assertTrue(row["matched"], row)


if __name__ == "__main__":
    unittest.main()
