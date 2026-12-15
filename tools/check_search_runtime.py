"""Check the prepared Python through an actual read-only Windows Codex shell."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

from codex_cli import child_environment, command, runtime_path


ROOT = Path(__file__).resolve().parents[1]
# Resolve python inside PowerShell, just as a normal agent command does.
PROBE = """
$ErrorActionPreference = 'Stop'
python -B -c 'import sys,json;print(json.dumps(sys.executable))'
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python -B -X utf8 skills/vegabond-knowledge/scripts/search.py search --project . --domain code --store each --brief --query 'agent instructions audit' --query '도구 호출 전 브리프' --no-cache --limit 3
exit $LASTEXITCODE
"""


def verify(output, expected):
    executable, response = output.splitlines()
    if Path(json.loads(executable)) != expected:
        raise ValueError("Shell did not select the prepared Python: " + executable)
    result = json.loads(response)
    pages = result["queries"]
    pairs = [(query, store) for query in ("agent instructions audit", "도구 호출 전 브리프")
             for store in ("knowledge", "records")]
    if not result["ok"] or [(q["query"], q["store"]) for q in pages] != pairs:
        raise ValueError("Expected two complete pairs of store results")
    if not all(q["ok"] and q["retrieval_ok"] for q in pages):
        raise ValueError("Incomplete lookup")
    targets = {"knowledge": "K-CODE-AGENT-INSTRUCTION-AUDIT", "records": "R-CODE-AGENT-BRIEF-ORDER"}
    for page in pages:
        if targets[page["store"]] not in [hit["id"] for hit in page["results"]]:
            raise ValueError("Missing expected candidate for {} in {}".format(page["query"], page["store"]))
    return dict(ok=True, executable=str(expected), entries=result["index"]["entries"], pages=len(pages))


@contextmanager
def replacement():
    """Build at the final venv path. Keep the original and any failed attempt."""
    cache = ROOT / ".cache/onestep"
    target = cache / "python-win"
    if target.resolve() != target or target.is_symlink():
        raise RuntimeError("Refusing a redirected runtime or cache")
    cache.mkdir(parents=True, exist_ok=True)
    lock = cache / "python-win.repair.lock"
    token = uuid.uuid4().hex[:12]
    backup = cache / ("python-win.backup-" + token)
    failed = cache / ("python-win.failed-" + token)
    with lock.open("x", encoding="utf-8") as stream:
        stream.write(token)
    try:
        previous = target.exists()
        if previous:
            if not (target / "pyvenv.cfg").is_file():
                raise RuntimeError("Expected an existing venv at " + str(target))
            target.rename(backup)
        try:
            target.mkdir()
            try:
                if previous:
                    print("Previous runtime: " + str(backup), file=sys.stderr)
                yield target
            except BaseException:
                if target.exists():
                    target.rename(failed)
                    print("Failed runtime: " + str(failed), file=sys.stderr)
                raise
        finally:
            if previous and not target.exists():
                backup.rename(target)
    finally:
        lock.unlink()


def repair(base, shell):
    if not base.is_absolute() or not base.is_file():
        raise RuntimeError("Specify the absolute path to a trusted base python.exe")
    base = base.resolve()
    target = ROOT / ".cache/onestep/python-win"
    if target in base.parents or target in Path(sys.executable).resolve().parents:
        raise RuntimeError("Use an independent Python outside python-win for repair")
    uv = shutil.which("uv")
    if not uv:
        raise RuntimeError("Offline repair requires uv and a cached PyYAML wheel")
    # The old runtime may not start. Probe the proposed base without selecting it
    # through the broken venv. Keep the same npm runner and read-only policy.
    env = child_environment(os.environ, windows=True)
    subprocess.run(command() + ["sandbox", "-c", 'sandbox_mode="read-only"', "--", str(base),
                                "-I", "-B", "-c", "import sys, venv; assert sys.version_info >= (3, 9)"],
                   cwd=ROOT, env=env, check=True, timeout=60)
    with replacement() as runtime:
        subprocess.run([str(base), "-I", "-B", "-m", "venv", "--without-pip", str(runtime)],
                       cwd=ROOT, check=True, timeout=90)
        subprocess.run([uv, "pip", "install", "--offline", "--no-python-downloads", "--no-config",
                        "--link-mode", "copy", "--only-binary=:all:", "--python",
                        str(runtime / "Scripts/python.exe"), "-r", str(ROOT / "tools/requirements-codex.txt")],
                       cwd=ROOT, check=True, timeout=90)
        return check(shell)


def check(shell):
    expected = runtime_path(ROOT / ".cache/onestep", windows=True) / "Scripts/python.exe"
    if not expected.is_file():
        raise RuntimeError("Prepare the checkout runtime first. See tools/codex_cli.md.")
    run = subprocess.run(
        [sys.executable, "-B", "tools/codex_cli.py", "sandbox", "-c", 'sandbox_mode="read-only"',
         "--", shell, "-NoProfile", "-NonInteractive", "-Command", PROBE],
        cwd=ROOT, stdout=subprocess.PIPE, timeout=120)
    if run.returncode:
        # Preserve the helper's JSON diagnostic on stdout and shell errors on stderr.
        if run.stdout:
            print(run.stdout.decode("utf-8", errors="replace").strip(), file=sys.stderr)
        raise RuntimeError("Read-only search exited with code {}".format(run.returncode))
    return verify(run.stdout.decode("utf-8"), expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repair", type=Path, metavar="BASE_PYTHON",
                        help="Explicitly rebuild python-win offline and verify it in the sandbox.")
    args = parser.parse_args()
    try:
        if os.name != "nt":
            raise RuntimeError("This check requires Windows.")
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            raise RuntimeError("PowerShell is unavailable.")
        result = repair(args.repair, shell) if args.repair else check(shell)
        print(json.dumps(result))
        return 0
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 1


if __name__ == "__main__":
    sys.exit(main())
