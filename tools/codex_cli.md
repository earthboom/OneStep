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
and starts its JavaScript entry with Node directly. On Windows it omits
`CODEX_WINDOWS_REGISTERED_CORE` from that child's environment. The parent,
sandbox and approval policy remain intact. Missing dependencies produce errors;
there is no fallback to the app binary or unsandboxed mode.

## Python and PyYAML inside the sandbox

For search on Windows, run the following from the full OneStep checkout after setup and after Python or Desktop updates.

```powershell
python -B tools/check_search_runtime.py
```

The [check](check_search_runtime.py) runs the launcher under the current Python, requests a read-only Codex sandbox, then uses PowerShell to resolve `python` as an agent would. It checks the selected executable and both knowledge and records for English and Korean questions with `--no-cache`. A successful result includes `"ok": true` and four pages. This opt-in check needs the full stores and the npm CLI's Windows sandbox command. It runs no model and installs nothing.

On Windows, the launcher prefers the checkout's `.cache/onestep/python-win` if present. Otherwise it uses `.cache/onestep/python`, also the location on other platforms. An absent runtime leaves the general CLI available. An incomplete selected runtime or failed isolated PyYAML parse stops launch. Fix the selected environment before retrying. The launcher prepends its Scripts directory (bin on POSIX) only to the child PATH. For a prepared Windows runtime, it removes inherited `PYTHONHOME` and `PYTHONPATH` from the child to keep the selected base and imports consistent. The project chosen by `-C` still owns the stores queried with `--project .`.

### Prepare or repair a Windows environment

After an update, a venv may still contain `Scripts/python.exe` but point to a removed base in `pyvenv.cfg`. Run the check above from an independent Python. For a missing or broken runtime, stop tasks using this checkout's venv. The following explicit repair uses the Python shipped alongside a trusted Desktop PowerShell and requires uv with the [pinned wheel](requirements-codex.txt) already cached. If your PowerShell is elsewhere, supply an absolute path to a trusted base Python 3.9+ instead. Run from the checkout root.

```powershell
$dependencies = Split-Path (Split-Path (Split-Path (Get-Command pwsh -ErrorAction Stop).Source))
$base = Join-Path $dependencies 'python/python.exe'
if (!(Test-Path -LiteralPath $base -PathType Leaf)) { throw 'Select a trusted base Python executable' }
python -B tools/check_search_runtime.py --repair $base
if ($LASTEXITCODE) { throw 'Search runtime repair failed' }
```

Only `--repair` performs setup. It first runs the proposed base in the read-only sandbox without using the broken venv. It keeps the old environment as `python-win.backup-<id>` under `.cache/onestep`, builds a standard venv at the final path, installs the cached wheel offline in copy mode and checks both stores through the launcher. A failed setup or check moves the incomplete venv to `python-win.failed-<id>` and restores the previous directory when possible. The original can still be broken. The operation never replaces an unrelated directory lacking `pyvenv.cfg`.

A forced termination or locked files may require recovery. Confirm no repair is running, inspect `python-win.repair.lock` for the operation ID, preserve any partial directory and restore the matching backup to its original path before clearing the stale lock. Repeat the check. Keep the base available for the venv's lifetime.

### Failure boundaries

- If a launcher cannot start its base interpreter, Python and the helper cannot diagnose it. Check the base inside the sandbox. A parent-side import can pass while the child fails.
- If Python starts but cannot read `yaml`, check whether files link to an inaccessible cache. Install independent copies in the project venv. A missing module and a permission failure require different remedies.
- A direct shell outside the launcher keeps its original PATH. To run search there, invoke the prepared interpreter explicitly, for example `& ./.cache/onestep/python-win/Scripts/python.exe -B skills/vegabond-knowledge/scripts/search.py search --project . --store each --brief --query "agent instructions audit" --no-cache`.
- The launcher leaves global PATH, system Python, ACLs, Codex configuration, sandbox and approvals unchanged. It cannot repair Desktop's own process provisioning. If a required lookup fails, report it and use the authorized canonical indexes and details.

## Verification

```powershell
python -B -m unittest discover -s tools -p test_codex_cli.py -v
python -B tools/codex_cli.py --version
python -B tools/check_search_runtime.py
```

The [workflow protocol](../skills/vegabond-knowledge/tests/workflow/README.md) covers fresh agent sessions. See the [original helper checks](../skills/vegabond-knowledge/tests/workflow/helper-results.md) and [Windows runtime replay](../skills/vegabond-knowledge/tests/workflow/2026-12-12-windows-runtime.md) for observed outcomes and limitations.
