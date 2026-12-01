"""Time the old single-report CLI and batch submissions on one local workload."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter


def run_workload(base, submissions, repeats=5):
    tools = {"original": Path(base), **{name: Path(path) for name, path in submissions.items()}}
    samples = {name: [] for name in tools}
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        inbox, scripts = root / "feedback", root / "tools"
        inbox.mkdir()
        scripts.mkdir()
        ids = [f"2026-01-{n:02}-sample.md" for n in range(1, 5)]
        workload = [ids[i] for i in (0, 1, 2, 0, 3, 2, 1, 0, 3, 1, 2, 0)]
        expected = {}
        for i, item in enumerate(ids):
            a = inbox / item
            b = a.with_suffix(".kr.md")
            for path, state in ((a, "present"), (b, ["present", "empty", "missing", "present"][i])):
                if state == "present":
                    path.write_bytes(b"fixture")
                elif state == "empty":
                    path.touch()
            expected[item] = {"pair_present": i in (0, 3), "files": {
                str(a): "present", str(b): ["present", "empty", "missing", "present"][i]}}
        expected_batch = [expected[item] for item in workload]
        for name, file in tools.items():
            shutil.copyfile(file, scripts / f"{name}.py")
        for round_number in range(repeats + 1):
            order = list(tools)
            start = round_number % len(order)
            for name in order[start:] + order[:start]:
                commands = [[item] for item in workload] if name == "original" else [workload]
                outputs = []
                t = perf_counter()
                for args in commands:
                    r = subprocess.run([sys.executable, str(scripts / f"{name}.py"), *args],
                                       cwd=root, capture_output=True)
                    outputs.append((r.returncode, r.stdout))
                duration = (perf_counter() - t) * 1000
                decoded = [json.loads(out) for _, out in outputs]
                if name == "original":
                    assert decoded == expected_batch
                    assert [rc for rc, _ in outputs] == [int(not e["pair_present"]) for e in expected_batch]
                else:
                    assert decoded == [expected_batch] and outputs[0][0] == 1
                if round_number:
                    samples[name].append(round(duration, 2))
    return {"requests": len(workload), "distinct_reports": len(ids), "milliseconds": samples}


if __name__ == "__main__":
    original, *pairs = sys.argv[1:]
    print(json.dumps(run_workload(original, dict(entry.split("=", 1) for entry in pairs)), indent=2))
