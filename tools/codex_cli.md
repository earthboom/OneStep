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

On 2026-11-30, npm Codex 0.163.0 inherited
`CODEX_WINDOWS_REGISTERED_CORE=1` from Desktop. Tool processes failed with
`registered Core launch requires an installed app`. Substituting the packaged
0.171.0-alpha.13.2 binary instead failed with
`app runtime provisioning service is unavailable; refusing helper fallback`.

The [official Windows sandbox source](https://github.com/openai/codex/blob/main/codex-rs/windows-sandbox-rs/src/app_package.rs)
shows the flag selects a registered package runner requiring app identity; it
does not authorize a process. A controlled probe kept the same npm binary and
read-only sandbox, omitted only that selector from the child environment, and
successfully executed a shell command.

The helper locates the npm package beside the PATH shim, checks its identity,
and starts its JavaScript entry with Node directly. On Windows it omits only
`CODEX_WINDOWS_REGISTERED_CORE` from that child's environment. The parent,
sandbox and approval policy remain intact. Missing dependencies produce errors;
there is no fallback to the app binary or unsandboxed mode.

## Python and PyYAML inside the sandbox

On this host, the inherited PATH listed Python 3.12 under the user's Local
Programs directory, but the read-only Codex sandbox could not resolve or run
that executable, even by absolute path. A separately installed Python 3.11.16
was executable there but had no PyYAML. Merely locating Python in the parent
shell therefore did not establish helper readiness.

A dedicated virtual environment is now prepared at `.cache/onestep/python`
using that sandbox-readable interpreter and the pinned dependency in
`tools/requirements-codex.txt`. This local directory is ignored by Git. To
prepare another checkout, first verify an interpreter inside its actual Codex
sandbox, then run these commands from the checkout in an authorized setup shell:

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

## Verification

```powershell
python -m unittest discover -s tools -v
python tools/codex_cli.py --version
```

Tests cover resolution, missing dependencies, child-only environment changes
and a real subprocess receiving literal arguments, Unicode stdin, cwd and
policy, while preserving stdout/stderr and its nonzero exit code. See the
[workflow protocol](../skills/vegabond-knowledge/tests/workflow/README.md) for
fresh-session checks of actual OneStep entry and knowledge application. The
[helper-runtime follow-up](../skills/vegabond-knowledge/tests/workflow/helper-results.md)
records fresh sessions using the real helper rather than native-store fallback.
