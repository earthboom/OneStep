"""Compare identical checks in declaration order, optimized serial order and two-worker dispatch."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


def trial(tools, repeats=1):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root/"policy.txt").write_text("Count ranges from 0 to 20.\nIf Count is less than 10, return true.\n"
                                      "Otherwise, return false.", encoding="utf8")
        specs = dict(limit=dict(requirement_text=dict(path="policy.txt", arguments=["Count"]),
                                strengthen=dict(parameters=["int"], returns="bool")))
        for name, duration in [("report", .18), ("export", .13), ("preview", .09), ("gate", .02), ("end", .065)]:
            specs[name] = dict(run=[name+".py"], expected="ok")
            (root/(name+".py")).write_text(f"import time\ntime.sleep({duration})\nprint('ok')", encoding="utf8")
        specs["gate"].update(risks=["incorrect approval"], control=dict(case="at threshold", expected="deny"),
                             depends_on=["limit"])
        specs["end"]["depends_on"] = ["gate"]
        (root/"review.json").write_text(json.dumps(specs), encoding="utf8")

        def change(broken):
            op = "<=" if broken else "<"
            (root/"gate.py").write_text(
                "import json, time\ntime.sleep(.02)\n"
                f"def decide(count):\n    return 'ok' if count {op} 10 else 'deny'\n"
                "print(json.dumps(dict(primary=decide(9), control=decide(10))))", encoding="utf8")

        def run(name, jobs, strategy, *flags):
            out = root/(name+".json")
            cmd = [sys.executable, "-B", tools/"selective_recheck.py", "review.json", *flags,
                   "--jobs", str(jobs), "--strategy", strategy]
            start = time.perf_counter()
            p = subprocess.run(cmd, cwd=root, timeout=45, capture_output=True)
            assert p.returncode == 0, p.stderr
            plan = json.loads(p.stdout)
            q = subprocess.run([*cmd, "--execute", plan["plan"], "--out", out], cwd=root,
                               timeout=45, capture_output=True)
            wall = round((time.perf_counter()-start)*1000, 2)
            assert q.returncode in (0, 1), q.stderr
            result = json.loads(q.stdout)
            assert result["passed"] == out.exists() == (q.returncode == 0)
            schedule = plan["schedule"]
            if flags:
                assert all(t["source"] == "measured" for t in schedule["tasks"].values())
            return dict(wall_ms=wall, method=schedule["method"], estimate_ms=schedule["estimate_ms"],
                        **{k: result[k] for k in ("passed", "executed", "failed", "waiting", "trials",
                                                 "timings_ms", "execution_ms", "first_failure_ms")}), result.get("sha256")

        change(False)
        warm, pin = run("warm", 1, "declared")
        assert warm["passed"] and pin
        flags = ["--full", "--baseline", "warm.json", "--trusted", pin]
        modes = [("declared", 1, "declared"), ("serial", 1, "auto"), ("parallel", 2, "auto")]
        rows = []
        for index in range(repeats):
            row = {}
            for broken in (False, True):
                change(broken)
                case = "fault" if broken else "normal"
                data = row[case] = {}
                offset = (index + int(broken)) % len(modes)
                for label, jobs, strategy in modes[offset:] + modes[:offset]:
                    record, _ = run(f"{case}-{index}-{label}", jobs, strategy, *flags)
                    data[label] = record
                    assert record["passed"] == (not broken)
                    assert record["failed"] == ({"gate": "mismatch"} if broken else {})
                    assert record["waiting"] == ({"end": ["gate"]} if broken else {})
                    expected = set(specs) - ({"limit", "end"} if broken else {"limit"})
                    assert set(record["executed"]) == expected and record["trials"] == len(expected)
                    if not broken:
                        assert record["timings_ms"]["end"][0] >= record["timings_ms"]["gate"][1]
            rows.append(row)
        return dict(warm=warm, rows=rows)


class ScheduleBenchmark(unittest.TestCase):
    def test_equivalent_outcomes(self):
        result = trial(Path(__file__).resolve().parents[1]/"tools")
        self.assertEqual(len(result["rows"][0]["fault"]), 3)
