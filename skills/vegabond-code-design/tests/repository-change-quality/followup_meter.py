"""Time a follow-up and record test runs on the delivered or comparison source."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def event(kind, **details):
    with (ROOT / "events.jsonl").open("a", encoding="utf8") as out:
        out.write(json.dumps(dict(event=kind, ns=time.perf_counter_ns(), **details)) + "\n")


def suite(work, selectors):
    return subprocess.run([sys.executable, "-B", "-m", "unittest", *(selectors or ["test_request"])],
                          cwd=work, capture_output=True)


if __name__ == "__main__":
    mode, *selectors = sys.argv[1:]
    if mode in ("start", "end"):
        event(mode)
    elif mode in ("suite", "alternative"):
        with tempfile.TemporaryDirectory() as name:
            work = ROOT
            if mode == "alternative":
                work = Path(name)
                with ZipFile(ROOT / "comparison.zip") as archive:
                    archive.extractall(work)
                shutil.copyfile(ROOT / "test_request.py", work / "test_request.py")
            result = suite(work, selectors)
        event(mode, selectors=selectors, rc=result.returncode,
              output=(result.stdout+result.stderr).decode("utf8", "replace")[-1400:])
        sys.stdout.buffer.write(result.stdout)
        sys.stderr.buffer.write(result.stderr)
        sys.exit(result.returncode)
    else:
        sys.exit("Expected start, suite, alternative or end.")
