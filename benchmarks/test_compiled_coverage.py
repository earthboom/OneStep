"""Replay compiled checks in isolated Git repositories on Windows."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
CSC = Path(os.environ.get("WINDIR", "C:/Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
CL = shutil.which("cl.exe")
CASES = {"miss": False, "hit": True, "wrong_output": False, "unused": False}


def invoke(root, tools, tool, *args):
    p = subprocess.run([sys.executable, "-B", tools / (tool + "_evidence.py"), "spec.json", *args],
                       cwd=root, capture_output=True, timeout=90)
    if p.returncode not in (0, 1):
        raise AssertionError((p.stdout, p.stderr))
    return json.loads(p.stdout)


def initialize(root, files):
    for name, text in dict(files, **{".gitignore": "*.exe\n*.pdb\n*.dll\n*.runtimeconfig.json\n*.deps.json\n"}).items():
        (root / name).write_text(text, encoding="utf8")
    for cmd in (["init", "-q"], ["add", "."], ["commit", "-qm", "base"]):
        subprocess.run(["git", "-c", "core.hooksPath=.no-hooks", "-c", "commit.gpgsign=false",
                        "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *cmd],
                       cwd=root, check=True, capture_output=True, timeout=15)


def run(tools, compiler, case):
    with tempfile.TemporaryDirectory(prefix="compiled coverage ") as tmp:
        root = Path(tmp).resolve() / "repo"
        root.mkdir()
        cpp = Path(compiler).name.lower() == "cl.exe"
        name = "price.cpp" if cpp else "price.cs"
        body = "static int price(int x) {\n    if (x < 0)\n        return 1;\n    return x;\n}\n"
        call = "0" if case == "unused" else "price(4)" if case == "miss" else "price(-1)"
        source = ("#include <stdio.h>\n" + body + 'int main(){ printf("%d",' + call + '); }\n'
                  if cpp else "class App {\n" + body + "static void Main(){ System.Console.WriteLine(" + call + "); }\n}")
        initialize(root, {name: source})
        (root / name).write_text(source.replace("return 1;", "return 0;"), encoding="utf8")
        spec = dict(source="price", check="display price", expected="4" if case == "miss" else
                    "9" if case == "wrong_output" else "0", targets=[name],
                    build=[Path(compiler).name.lower(), name], run=["price.exe"])
        (root / "spec.json").write_text(json.dumps({"R": spec}))
        out = root.parent / "result.json"
        r = invoke(root, tools, "run", "R", "--out", out, "--build", compiler, name, "--", "price.exe")
        a = invoke(root, tools, "check", "--results", out, "--trusted", r["sha256"])
        return dict(complete=a["complete"], matched=a["complete"] == CASES[case], status=r["status"],
                    coverage=a["execution_coverage"]["status"])


def trial(tools):
    return {lang: {case: run(tools, compiler, case) for case in CASES}
            for lang, compiler in [("cpp", CL), ("csharp", CSC)]}


@unittest.skipUnless(os.name == "nt" and CL and CSC.is_file() and os.environ.get("INCLUDE"),
                     "Requires MSVC developer shell, Visual Studio coverage and .NET Framework")
class CompiledCoverage(unittest.TestCase):
    def test_decisions(self):
        for lang, rows in trial(TOOLS).items():
            for case, row in rows.items():
                with self.subTest(lang=lang, case=case):
                    self.assertTrue(row["matched"], row)
                    self.assertEqual(row["status"], "FAIL" if case == "wrong_output" else "PASS")
                    self.assertEqual(row["coverage"], "covered" if case == "hit" else "incomplete")


if __name__ == "__main__":
    unittest.main()
