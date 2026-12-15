"""End-to-end, paired benchmark of full and selective local verification."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

EXAMPLE = Path(__file__).resolve().parent/"examples/confirmation"
CSC = Path(os.environ.get("WINDIR", "C:/Windows"))/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"


def trial(tools, repeats=1, compiled=False, encoder=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("policy.txt", "orders.py", "limits.py", "checks.py", "review.json"):
            shutil.copyfile(EXAMPLE/name, root/name)
        spec = json.loads((root/"review.json").read_bytes())
        spec.update(end=dict(depends_on=["checkout"], run=["end.py"], expected="done"),
                    other=dict(run=["other.py"], expected="other"))
        flags = []
        if compiled:
            flags = ["--compiler", str(CSC), "--context", "Windows Framework v4.0.30319"]
            spec.update(quota=dict(targets=["Quota.cs"]),
                        billing=dict(targets=["Billing.cs"], run=["billing.exe"], expected="ok",
                                     build=["csc.exe", "Quota.cs", "Billing.cs"]))
            (root/"Quota.cs").write_text("class Quota { public static bool Applies(int n) { return n < 5; } }")
            (root/"Billing.cs").write_text('class Billing { static void Main(){ System.Console.WriteLine(Quota.Applies(5)?"bad":"ok"); } }')
        (root/"review.json").write_text(json.dumps(spec), encoding="utf8")
        (root/"end.py").write_text("print('done')")
        (root/"other.py").write_text("print('other')")
        (root/"external.py").write_text("X = 1")
        count = 0

        def pair(*args):
            nonlocal count
            count += 1
            out = root/f"result-{count}.json"
            cmd = [sys.executable, "-B", tools/"selective_recheck.py", "review.json", *flags, *args]
            start = time.perf_counter()
            p = subprocess.run(cmd, cwd=root, capture_output=True, timeout=60)
            assert p.returncode == 0, p.stderr
            plan = json.loads(p.stdout)
            q = subprocess.run([*cmd, "--execute", plan["plan"], "--out", out], cwd=root, capture_output=True, timeout=120)
            elapsed = round((time.perf_counter()-start)*1000, 2)
            assert q.returncode in (0, 1), q.stderr
            r = json.loads(q.stdout)
            assert r["passed"] == out.is_file() == (q.returncode == 0)
            tokens = sum(len(encoder.encode_ordinary(b.decode("utf8"))) for b in (p.stdout, q.stdout)) if encoder else None
            return dict(ms=elapsed, stdout_bytes=len(p.stdout)+len(q.stdout), stdout_tokens=tokens,
                        **{k: r[k] for k in ("passed","failed","waiting","executed","reused","trials","builds","mutations")}), out, r.get("sha256")

        cold, base, pin = pair()
        assert cold["passed"] and not cold["reused"]
        baseline = ["--baseline", base.name, "--trusted", pin]
        edits = dict(unchanged=None, unrelated=("other.py", "print('other')\n"),
                     provider=("limits.py", "def allowed(count):\n    return 0 <= count and count < 10\n"),
                     intermediate=("orders.py", "from limits import allowed\ndef checkout(n):\n    return bool(allowed(n))"),
                     regression=("limits.py", "def allowed(count):\n    return count <= 10\n"),
                     uncertain=("external.py", "X = 2"))
        if compiled:
            edits["compiled"] = ("Quota.cs", "class Quota { public static bool Applies(int n) { return n < 5; } }\n")
        rows = []
        for index in range(repeats):
            row = {}
            for case, edit in edits.items():
                if edit:
                    path = root/edit[0]
                    old = path.read_bytes()
                    path.write_text(edit[1], encoding="utf8")
                data = row[case] = {}
                for label in (("full", "selective") if index%2 == 0 else ("selective", "full")):
                    data[label] = pair(*baseline, *(["--full"] if label == "full" else []))[0]
                full, selected = data["full"], data["selective"]
                assert full["passed"] == selected["passed"] == (case != "regression")
                assert full["failed"] == selected["failed"] and full["waiting"] == selected["waiting"]
                assert not full["reused"]
                expected = dict(unchanged=[], unrelated=["other"], provider=["checkout","end"],
                                intermediate=["checkout","end"], regression=["checkout"],
                                uncertain=full["executed"], compiled=["billing"])
                assert set(selected["executed"]) == set(expected[case]), (case, selected)
                if case == "regression":
                    assert selected["failed"] == {"checkout":"baseline_failed"} and selected["waiting"] == {"end":["checkout"]}
                if compiled:
                    assert (selected["builds"] > 0) == (case in ("compiled", "uncertain"))
                if edit:
                    path.write_bytes(old)
            rows.append(row)
        return dict(cold=cold, rows=rows)


class SelectiveBenchmark(unittest.TestCase):
    def test_paired(self):
        trial(Path(__file__).resolve().parents[1]/"tools")
