"""Replay the fixed grader against reviewed source snapshots in the saved receipts."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
GROUPS = {
    "rota": ["legacy.closed","legacy.wrap","feature.empty","feature.priority","feature.wrap","feature.merge"],
    "layers": ["legacy.inherit","legacy.fresh","feature.presence","feature.diverged","feature.overlap"],
    "signal": ["legacy.snapshot","legacy.duplicates","feature.nested","feature.cancel","feature.exception"],
}


def assess(case, files):
    with tempfile.TemporaryDirectory() as folder:
        for name, body in files.items():
            if not name.endswith(".py") or not name[:-3].isidentifier():
                raise ValueError(name)
            (Path(folder) / name).write_text(body, encoding="utf-8")
        try:
            run = subprocess.run([sys.executable, "-I", "-B", str(HERE / "grade.py"), case, folder],
                                 capture_output=True, text=True, timeout=15)
        except subprocess.TimeoutExpired:
            return dict.fromkeys(GROUPS[case], False)
        if run.returncode:
            return dict.fromkeys(GROUPS[case], False)
        result = json.loads(run.stdout)
        assert list(result) == GROUPS[case]
        return result


if __name__ == "__main__":
    data = json.loads((HERE / "observations.json").read_text(encoding="utf-8"))
    for r in data:
        actual = assess(r["worker"].split("-")[0],r["files"])
        if r["checks"] != actual:
            raise ValueError(r["worker"])
        print(r["worker"],r["attempt"],[k for k,v in actual.items() if not v])
