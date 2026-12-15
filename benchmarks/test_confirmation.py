"""Compare live dependency promotion with static discovery on repeatable projects."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

EXAMPLE = Path(__file__).resolve().parent/"examples/confirmation"
CSC = Path(os.environ.get("WINDIR", "C:/Windows"))/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
CL = shutil.which("cl.exe")


def trial(tools, previous=False):
    cases = dict(chain="confirmed", output="confirmed", unused="missing_or_mixed_call_path",
                 ignored="no_detected_change", crash="invalid_mutation_run", baseline="baseline_failed",
                 mixed="missing_or_mixed_call_path", stale="stale")
    if os.name == "nt" and CL:
        cases["cpp"] = "confirmed"
    if os.name == "nt" and CSC.is_file():
        cases["csharp"] = "confirmed"
    report = {}
    for case, expected in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("review.json", "checks.py", "orders.py", "limits.py", "policy.txt"):
                shutil.copyfile(EXAMPLE/name, root/name)
            spec = json.loads((root/"review.json").read_bytes())
            flags = []
            if case in ("cpp", "csharp"):
                if case == "cpp":
                    compiler = CL
                    body = {"limit.h": "inline bool allow(int n) { return n < 10; }",
                            "app.cpp": '#include "limit.h"\n#include <cstdio>\nint main(){ puts(allow(10)?"bad":"ok"); }'}
                    build = ["cl.exe", "app.cpp"]
                else:
                    compiler = str(CSC)
                    body = {"Limit.cs": "class Limit { public static bool Allow(int n) { return n < 10; } }",
                            "App.cs": 'class App { static void Main(){ System.Console.WriteLine(Limit.Allow(10)?"bad":"ok"); } }'}
                    build = ["csc.exe", "Limit.cs", "App.cs"]
                for name in ("limits.py", "checks.py", "orders.py"):
                    (root/name).write_text("", encoding="utf8")
                for name, content in body.items():
                    (root/name).write_text(content, encoding="utf8")
                spec["limit"]["targets"] = [list(body)[0]]
                spec["checkout"].update(targets=[list(body)[1]], build=build, run=["app.exe"])
                flags = ["--compiler", compiler]
            elif case not in ("chain", "stale"):
                scripts = dict(output="print('bad' if checkout(10) else 'ok')",
                               ignored="checkout(10)\nprint('ok')", unused="print('ok')",
                               crash="if checkout(10): raise RuntimeError()\nprint('ok')",
                               baseline="assert checkout(10)\nprint('ok')",
                               mixed="checkout(10)\nassert not __import__('limits').allowed(10)\nprint('ok')")
                (root/"checks.py").write_text("from orders import checkout\n"+scripts[case], encoding="utf8")
            (root/"review.json").write_text(json.dumps(spec), encoding="utf8")

            def run(*args):
                return subprocess.run([sys.executable, "-B", tools/"requirement_impact.py", "review.json",
                                       "--discover", *args], cwd=root, capture_output=True, timeout=60)

            scan = run()
            assert scan.returncode == 1, scan.stderr
            edge, = [h for h in json.loads(scan.stdout)["discovery"]["candidates"] if h["kind"] == "dependency"]
            if previous:
                report[case] = "candidate"
                continue
            if case == "stale":
                (root/"orders.py").write_text("from limits import allowed\n", encoding="utf8")
            p = run("--confirm", edge["id"], *flags)
            if case == "stale":
                assert p.returncode == 2 and b"stale" in p.stderr
                report[case] = "stale"
                continue
            assert p.returncode == int(expected != "confirmed"), (case, p.stderr, p.stdout[:500])
            r = json.loads(p.stdout)
            proof, = r["discovery"]["confirmations"]
            assert r["dependencies"]["checkout"] == (["limit"] if expected == "confirmed" else [])
            if expected == "confirmed":
                assert proof["status"] == "confirmed"
                assert proof["trials"][0]["result"] == proof["trials"][-1]["result"] == "match"
                assert proof["trials"][-2]["result"] == proof["trials"][-3]["result"] == proof["reason"]
                report[case] = proof["status"]
            else:
                assert proof["status"] == "pending" and proof["reason"] == expected
                report[case] = proof["reason"]
    return report


class ConfirmationBenchmark(unittest.TestCase):
    def test_confirmation(self):
        trial(Path(__file__).resolve().parents[1]/"tools")
