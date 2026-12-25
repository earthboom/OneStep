# Use one Git checkout across projects

## Request OneStep from another session

Run `python3 link_project.py --register` once per PC from the checkout with Python 3.8+ (Windows users can use `py -3`). Verify with `--register --check`. This updates user instructions for Codex, Claude Code and Gemini CLI. After moving OneStep, repeat registration. In a fresh session request a connection, personal use or OneStep for this task only. Task-only use leaves setup unchanged. For an existing session provide the full checkout path.

## Personal connection in a Git worktree

Use personal mode when team rules protect instructions. A connection request without a scope also defaults to personal use if team instruction files are tracked. A direct CLI call on a new project defaults to shared mode.

```sh
python3 link_project.py "/path/to/team-project" --local
python3 link_project.py "/path/to/team-project" --local --check
```

Each worktree has its own `onestep-local.json` in the private directory from `git rev-parse --absolute-git-dir`. Team files, existing edits and the Git index stay intact. The check lists registered hosts. Plain `--check` recognizes a personal binding. Rebind after moving OneStep. To stop personal use remove only the private marker. Team rules remain. A matching shared link can coexist. Other checkouts and the portable kit conflict.

## Shared connection

From the parent directory run the following commands. Absolute paths on another drive also work.

```sh
git clone https://github.com/earthboom/OneStep.git OneStep
python3 OneStep/link_project.py "My Game"
python3 OneStep/link_project.py "My Game" --check
```

The linker merges a marked block into `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and any nonempty `AGENTS.override.md`. It recognizes the original unedited ZIP rule. Review customized ZIP or nonstandard entry files manually. Share the team instructions and `.onestep/.gitignore`. The ignored `.onestep/checkout.local.json` selects the checkout relative to the project or by absolute path. Only an absent pointer falls back to `../OneStep`. Rebind other layouts on another PC.

Open a fresh task with checkout read access. Both modes follow Agent and Scout on disk, including local edits. To receive published changes elsewhere use `git -C OneStep pull --ff-only` from the parent. A pull cannot replace blocks copied into other projects.

## Check and refresh projects

New links enter a private inventory at `~/.onestep/projects.json` or under `ONESTEP_HOME`. Keep this machine-specific file private. For older links use `--track` once per root. It validates the existing connection without installing anything in the project. The list is explicit and never scans drives. To forget a retired root remove its entry from the local JSON object.

```sh
python3 link_project.py --track "/path/to/existing-project"
python3 link_project.py --list
python3 link_project.py --doctor
python3 link_project.py --check-all
python3 link_project.py --update-all
python3 link_project.py --check-all
```

Doctor reports host registration and local Python support. Both checks flag stale or conflicting links with a nonzero exit. Bulk update replaces only exact previous templates in shared links. Personal links, direct references, junctions, custom text and missing files are never rewritten. Errors in one project do not prevent checking the others. Updates are atomic per file. Inspect exceptions before repeating setup.

## Host details

The Gemini CLI `onestep-personal` extension uses the registered Python and linker at SessionStart. Its hook checks upward to the nearest Git boundary and recognizes shared blocks even outside Git. Personal markers take precedence. It adds Agent and Scout, plus root `AGENTS.md` when linked directly from `GEMINI.md`. Other links are followed on demand. Unlinked projects supply no context. Disabling extensions or hooks disables this path.

For web sessions use an authorized GitHub connection or refresh the [portable snapshot](../portable/README.md). See [development comparisons](examples/development/agent-parity/README.md) for matching caller contracts across hosts.
