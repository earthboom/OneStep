"""Run the PATH npm Codex CLI without inheriting the Desktop runtime selector.

Usage: python tools/codex_cli.py <normal Codex arguments>
Sandbox, approval policy, configuration, cwd and stdio remain unchanged.
Check the checkout's prepared Python before prepending it to the child PATH.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def command():
    shim = shutil.which("codex")
    if not shim:
        raise RuntimeError("The npm @openai/codex CLI is not on PATH.")
    package = Path(shim).parent / "node_modules/@openai/codex"
    try:
        metadata = json.loads((package / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError("Expected an npm @openai/codex install next to the PATH shim; no app fallback.") from exc
    if metadata.get("name") != "@openai/codex":
        raise RuntimeError("The selected package is not @openai/codex.")
    entry = package / "bin/codex.js"
    if not entry.is_file():
        raise RuntimeError("The npm package is missing bin/codex.js.")
    local_node = Path(shim).parent / "node.exe"
    node = str(local_node) if local_node.is_file() else shutil.which("node")
    if not node:
        raise RuntimeError("Node.js is required by the npm Codex CLI.")
    return [node, str(entry)]


def runtime_path(cache, windows):
    """Prefer an explicitly prepared Windows venv, even if it needs repair."""
    dedicated = cache / "python-win"
    return dedicated if windows and dedicated.exists() else cache / "python"


def python_directory(runtime):
    """Use an explicitly prepared project runtime; never install on launch."""
    if not runtime.exists():
        return None
    directory = runtime / ("Scripts" if os.name == "nt" else "bin")
    executable = directory / ("python.exe" if os.name == "nt" else "python")
    if not executable.is_file():
        raise RuntimeError("Incomplete OneStep Python runtime: {}".format(runtime))
    probe = subprocess.run([str(executable), "-I", "-B", "-c",
                            "import sys; print('started', flush=True); "
                            "assert sys.version_info >= (3, 9); print('supported', flush=True); "
                            "import yaml; assert yaml.safe_load('ready: true')['ready'] is True"],
                           capture_output=True, timeout=30)
    if probe.returncode:
        if b"started" not in probe.stdout.splitlines():
            reason = "cannot start its base interpreter (exit {})".format(probe.returncode)
        elif b"supported" not in probe.stdout.splitlines():
            reason = "requires Python 3.9+"
        else:
            reason = "cannot load PyYAML"
        raise RuntimeError("OneStep Python runtime {} at {}. See tools/codex_cli.md.".format(reason, runtime))
    return str(directory)


def child_environment(environ, windows, python_dir=None):
    # This flag selects Desktop's registered package launcher; it is not a
    # sandbox/approval switch. Keep every permission and sandbox setting intact.
    omit = {"CODEX_WINDOWS_REGISTERED_CORE"}
    if python_dir:
        # Do not let the parent replace the selected interpreter base or its modules.
        omit.update({"PYTHONHOME", "PYTHONPATH"})
    child = {key: value for key, value in environ.items()
             if not (windows and key.upper() in omit)}
    if python_dir:
        path_keys = [key for key in child if (key.upper() if windows else key) == "PATH"]
        old_path = child.get(path_keys[0], "") if path_keys else ""
        for key in path_keys:
            del child[key]
        child["PATH"] = python_dir + ((";" if windows else ":") + old_path if old_path else "")
    return child


def main(argv=None):
    try:
        cmd = command()
        cache = Path(__file__).resolve().parents[1] / ".cache/onestep"
        runtime = runtime_path(cache, windows=os.name == "nt")
        return subprocess.run(
            cmd + list(sys.argv[1:] if argv is None else argv),
            env=child_environment(os.environ, windows=os.name == "nt",
                                  python_dir=python_directory(runtime)),
        ).returncode
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print("codex_cli: {}".format(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
