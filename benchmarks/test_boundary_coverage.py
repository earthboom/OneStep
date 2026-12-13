"""Compare exact threshold execution with broad branch and line coverage."""
import json
from pathlib import Path
import tempfile
import unittest

from test_compiled_coverage import CL, CSC, initialize, invoke, TOOLS

CASES = {"one_side": ([7, 9], False), "far": ([1, 20], False),
         "skip_equal": ([9, 11], False), "all": ([9, 10, 11], True)}


def trial(tools, lang, key):
    values, expected = CASES[key]
    with tempfile.TemporaryDirectory(prefix="bounds ") as tmp:
        root = Path(tmp) / "repo"
        root.mkdir()
        name = "price." + lang
        oracle = "".join("1" if n < 10 else "0" for n in values)
        args = []
        if lang == "py":
            source = "def price(n):\n    if n < 10:\n        return 1\n    return 0\n"
            source += "".join(f"print(price({n}),end='')\n" for n in values)
            spec = dict(run=[name])
        else:
            cpp = lang == "cpp"
            compiler = CL if cpp else CSC
            body = "static int price(int n) {\n    if (n < 10)\n        return 1;\n    return 0;\n}\n"
            if cpp:
                calls = "".join(f'printf("%d", price({n}));' for n in values)
                source = "#include <stdio.h>\n" + body + "int main() {" + calls + "}\n"
            else:
                calls = "".join(f"System.Console.Write(price({n}));" for n in values)
                source = "class Host {\n" + body + "static void Main() {" + calls + "} }\n"
            spec = dict(build=[Path(compiler).name.lower(), name], run=["app.exe"])
            args = ["--build", compiler, name]
        initialize(root, {name: source.replace("< 10", "< 8")})
        (root / name).write_text(source, encoding="utf8")
        spec.update(source="price policy", check="test prices", expected=oracle, targets=[name])
        (root / "spec.json").write_text(json.dumps({"T": spec}))
        out = root.parent / "report.json"
        captured = invoke(root, tools, "run", "T", "--out", out, *args, "--", *spec["run"])
        audit = invoke(root, tools, "check", "--results", out, "--trusted", captured["sha256"])
        return dict(expected=expected, complete=audit["complete"], matched=audit["complete"] == expected,
                    status=captured["status"], missing=audit["execution_coverage"]["files"][0]["missing"])


class ThresholdTest(unittest.TestCase):
    def test_python(self):
        for key in CASES:
            row = trial(TOOLS, "py", key)
            self.assertEqual(row["status"], "PASS")
            self.assertTrue(row["matched"], row)


if __name__ == "__main__":
    unittest.main()
