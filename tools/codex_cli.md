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

On Windows, the launcher prefers the checkout's `.cache/onestep/python-win` if present. Otherwise it uses `.cache/onestep/python`, also the location on other platforms. An absent runtime leaves the general CLI available. An incomplete selected runtime or failed isolated PyYAML parse stops launch. Fix the selected environment before retrying. The launcher prepends its Scripts directory (bin on POSIX) only to the child PATH. For a prepared Windows runtime, it removes inherited `PYTHONHOME` from the child so a parent uv interpreter cannot override the venv's base. The project chosen by `-C` still owns the stores queried with `--project .`.

### Prepare a Windows environment

Use a trusted Python 3.9+ executable that the restricted shell can actually run. For example, in a Desktop shell whose PowerShell comes from the packaged runtime, check the sibling Python if available. Otherwise supply the absolute path to a trusted installation. Run the setup commands in an authorized shell at the checkout root. Use a fresh destination and keep any existing environment until its replacement has been verified.

```powershell
$dependencies = Split-Path (Split-Path (Split-Path (Get-Command pwsh).Source))
$base = Join-Path $dependencies 'python/python.exe'
if (!(Test-Path -LiteralPath $base -PathType Leaf)) { throw 'Select an installed Python executable' }
python -B tools/codex_cli.py sandbox -c 'sandbox_mode="read-only"' -- $base -I -B -c "import sys, venv; print(sys.version)"
if ($LASTEXITCODE) { throw 'Base Python unavailable inside sandbox' }
$envDir = '.cache/onestep/python-win'
if (Test-Path -LiteralPath $envDir) { throw 'Choose a fresh destination before setup' }
& $base -I -B -m venv --without-pip $envDir
if ($LASTEXITCODE) { throw 'venv creation failed' }
$exe = Join-Path $envDir 'Scripts/python.exe'
uv pip install --offline --link-mode copy --only-binary=:all: --python $exe -r tools/requirements-codex.txt
if ($LASTEXITCODE) { throw 'Check the pinned wheel is cached for this Python' }
python -B tools/check_search_runtime.py
```

The offline example uses uv and a cached wheel. With authorized package access, standard `venv` with pip and a binary install of [the pinned requirement](requirements-codex.txt) in that venv also works as a setup method. Keep the Python installation available for the venv's lifetime. A versioned Desktop package can move during updates. If its base disappears, prepare a new venv from a verified base and repeat the check.

### Failure boundaries

- If a launcher cannot start its base interpreter, Python and the helper cannot diagnose it. Check the base inside the sandbox. A parent-side import can pass while the child fails.
- If Python starts but cannot read `yaml`, check whether files link to an inaccessible cache. Install independent copies in the project venv. A missing module and a permission failure require different remedies.
- A direct shell outside the launcher keeps its original PATH. To run search there, invoke the prepared interpreter explicitly, for example `& ./.cache/onestep/python-win/Scripts/python.exe -B skills/vegabond-knowledge/scripts/search.py search --project . --store each --brief --query "agent instructions audit" --no-cache`.
- The launcher leaves global PATH, system Python, ACLs, Codex configuration, sandbox and approvals unchanged. It cannot repair Desktop's own process provisioning. If a required lookup fails, report it and use the authorized canonical indexes and details.

## Verification

```powershell
python -B -m unittest discover -s tools -v
python -B tools/codex_cli.py --version
python -B tools/check_search_runtime.py
```

The [workflow protocol](../skills/vegabond-knowledge/tests/workflow/README.md) covers fresh agent sessions. See the [original helper checks](../skills/vegabond-knowledge/tests/workflow/helper-results.md) and [Windows runtime replay](../skills/vegabond-knowledge/tests/workflow/2026-12-12-windows-runtime.md) for observed outcomes and limitations.
