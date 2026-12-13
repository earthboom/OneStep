"""Check the prepared Python through an actual read-only Windows Codex shell."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from codex_cli import runtime_path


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


def main():
    try:
        if os.name != "nt":
            raise RuntimeError("This check requires Windows.")
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            raise RuntimeError("PowerShell is unavailable.")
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
        print(json.dumps(verify(run.stdout.decode("utf-8"), expected)))
        return 0
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 1


if __name__ == "__main__":
    sys.exit(main())
