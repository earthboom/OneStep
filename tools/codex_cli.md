# Standalone Codex CLI from Desktop on Windows

When starting another Codex process from Desktop's shell, use:

```powershell
python C:/Projects/OneStep/tools/codex_cli.py exec -C C:/Projects/OneStep --sandbox read-only "Review the project instructions."
```

Normal Codex arguments are forwarded unchanged. Use `--sandbox workspace-write`
for local edits. Interactive use is forwarded too, but verification covers
`exec`. Requires Python 3.8+, Node.js and npm `@openai/codex` on PATH. The helper
does not install, log in, update or change configuration. It preserves cwd,
stdio, exit code, sandbox and approval settings; `-C` selects the project.

## Diagnosed boundary

The helper locates the npm package beside the PATH shim, checks its identity,
and starts its JavaScript entry with Node directly. On Windows it omits only
`CODEX_WINDOWS_REGISTERED_CORE` from that child's environment. The parent,
sandbox and approval policy remain intact. Missing dependencies produce errors;
there is no fallback to the app binary or unsandboxed mode.

## Python and PyYAML inside the sandbox

Prepare a sandbox-readable Python environment at `.cache/onestep/python` using
the pinned dependency in `tools/requirements-codex.txt`. This machine-local
runtime is not distributed with the repository. From an authorized setup shell:

```powershell
$pythonForSandbox = '<absolute path to the verified Python 3.9+ executable>'
& $pythonForSandbox -m venv .cache/onestep/python
& ./.cache/onestep/python/Scripts/python.exe -m pip install --only-binary=:all: -r tools/requirements-codex.txt
```

The launcher checks this existing environment with an isolated Python/PyYAML
parse probe, then prepends its `Scripts` directory (`bin` on POSIX) to the
child PATH. Existing PATH entries and permission settings remain intact.
Incomplete environments or failed imports produce an error instead of silently
selecting another Python. An absent environment leaves general Codex usage
available, but does not promise search-helper readiness. Launch performs no
installation and does not change global PATH, Python, ACLs or Codex config.

The environment is relative to this launcher's checkout, not the task's `-C`
directory; linked/synthetic projects can use the same dependency runtime while
the search helper's `--project .` still selects their own stores. A Windows venv
continues to depend on its base interpreter: recreate it if that installation
moves. Verify `python` resolution and a real helper call in the sandbox after
setup; the launcher's parent-side import probe alone is insufficient evidence.

The raw `codex` shim and Desktop installation are unchanged: use this helper for
the affected nested invocation. This is a scoped workaround, not a repair of
the app's provisioning service. A terminal without the inherited selector may
not need it. Other executable/alias failures require separate handling.
