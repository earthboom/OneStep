"""Compare static, history-only and exploratory order with held-out faults. Never train on measured runs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


def trial(tools, repeats=1, *, compare_semantics=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root/"policy.txt").write_text("Count ranges from 0 to 20.\nIf Count is less than 10, return true.\n"
                                      "Otherwise, return false.", encoding="utf8")
        names = ["alpha", "beta", "gamma"]
        specs = dict(policy=dict(requirement_text=dict(path="policy.txt", arguments=["Count"]),
                                 strengthen=dict(parameters=["int"], returns="bool")))

        def provider(name, expression):
            (root/(name+"_rules.py")).write_text(f"def allowed(n):\n    return {expression}\n", encoding="utf8")

        for name in names:
            provider(name, "n < 10")
            specs[name+"_source"] = dict(targets=[name+"_rules.py"])
            specs[name] = dict(run=[name+".py"], expected="ok", estimate_ms=300)
            (root/(name+".py")).write_text(f"from {name}_rules import allowed\n"
                                           "assert allowed(9) and not allowed(10)\nprint('ok')", encoding="utf8")
        specs["end"] = dict(depends_on=names, run=["end.py"], expected="done")
        (root/"end.py").write_text("print('done')", encoding="utf8")
        (root/"review.json").write_text(json.dumps(specs), encoding="utf8")

        def run(label, previous, broken=None, train=False):
            out = root/(label+".json")
            history = root/(label+"-history.json")
            cmd = [sys.executable, "-B", tools/"selective_recheck.py", "review.json",
                   "--jobs", "1", "--full", *previous]
            start = time.perf_counter()
            p = subprocess.run(cmd, cwd=root, capture_output=True, timeout=60)
            assert p.returncode == 0, p.stderr
            plan = json.loads(p.stdout)
            q = subprocess.run([*cmd, "--execute", plan["plan"], "--out", out,
                                *(["--learning-out", history] if train else [])],
                               cwd=root, capture_output=True, timeout=60)
            elapsed = round((time.perf_counter()-start)*1000, 2)
            assert q.returncode == int(bool(broken)), q.stderr
            r = json.loads(q.stdout)
            assert r["passed"] == out.is_file() == (not broken)
            assert r["failed"] == ({broken: "baseline_failed"} if broken else {})
            assert r["waiting"] == ({"end": [broken]} if broken else {})
            assert set(r["executed"]) == set(names if broken else names+["end"])
            tasks = plan["schedule"]["tasks"]
            data = dict(wall_ms=elapsed, semantic={k: t["semantic"] for k, t in tasks.items() if "semantic" in t},
                        exploration={k: t["exploration"] for k, t in tasks.items()
                                                      if "exploration" in t}, weights={k: t["weight"] for k, t in tasks.items()},
                        **{k: r[k] for k in ("passed", "failed", "waiting", "executed", "trials",
                                             "mutations", "execution_ms", "first_failure_ms")})
            flags = ["--learning", history.name, "--learning-sha256", r["learning_sha256"]] if train else []
            return data, flags

        warm, flags = run("warm", [], train=True)
        provider("gamma", "n <= 10")
        found, flags = run("found", flags, "gamma", True)
        provider("gamma", "0 <= n and n < 10")
        restored, flags = run("restored", flags, train=True)
        rows = []
        modes = ["explore", "semantic"] if compare_semantics else ["static", "adaptive", "explore", "semantic"]
        options = {"static": [], "adaptive": [*flags, "--strategy", "history"],
                   "explore": [*flags, "--strategy", "explore"], "semantic": flags}
        cases = [("normal", None), ("recurring", "gamma"), ("new", "alpha"), ("mixed", "gamma"),
                 ("reverse", "beta")]
        baseline = {path: path.read_bytes() for path in root.glob("*_rules.py")}
        for i in range(repeats):
            row = {}
            for j, (case, broken) in enumerate(cases):
                if case == "mixed":
                    provider("beta", "n < 10 and n >= 0")
                if case == "reverse":
                    provider("gamma", "n < 10 and n >= 0")
                if broken:
                    provider(broken, "n < 9")
                data = row[case] = {}
                offset = (i+j) % len(modes)
                for mode in modes[offset:] + modes[:offset]:
                    data[mode], _ = run(f"{case}-{i}-{mode}", options[mode], broken)
                # Restore the actual provider bytes even when a different provider failed.
                for path, contents in baseline.items():
                    path.write_bytes(contents)
                assert all(path.read_bytes() == contents for path, contents in baseline.items())
                if not compare_semantics:
                    a, b = data["static"], data["adaptive"]
                    assert a["executed"][0] == "alpha" and b["executed"][0] == "gamma"
                    assert a["weights"]["gamma"] < b["weights"]["gamma"]
                c = data["explore"]
                assert c["executed"][0] == {"normal": "beta", "recurring": "gamma",
                                            "new": "alpha", "mixed": "beta", "reverse": "beta"}[case], (case, c)
                assert c["exploration"]["beta"]["deferred"] == 3
                expected_changes = {"beta", "gamma"} if case in ("mixed", "reverse") else {broken} if broken else set()
                assert {k for k in names if c["exploration"][k]["signal"] == "changed"} == expected_changes
                d = data["semantic"]
                assert d["executed"][0] == (broken or "beta"), (case, d)
                if case in ("mixed", "reverse"):
                    assert d["semantic"]["gamma"]["similar_recovery"] == (case == "mixed")
                for k in ("passed", "failed", "waiting", "trials", "mutations"):
                    assert all(v[k] == c[k] for v in data.values()), (case, k, data)
            rows.append(row)
        return dict(training=[warm, found, restored], rows=rows)


class AdaptiveBenchmark(unittest.TestCase):
    def test_held_out_outcomes(self):
        trial(Path(__file__).resolve().parents[1]/"tools")
