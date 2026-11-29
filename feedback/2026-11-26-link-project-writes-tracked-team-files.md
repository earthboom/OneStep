# Feedback: link_project.py writes its rule block into tracked team instruction files

- Date: 2026-11-26
- OneStep version used: 99cd60c (2026-11-26)
- Relevant skills/instructions: `link_project.py`; user-level "Connect this project" instruction
- Kind: problem
- Status: verifying
- Task context: A shared team game repository whose `AGENTS.md` and `CLAUDE.md` are Git-tracked team instructions. The user already loads OneStep through a Git-excluded personal file (`CLAUDE.local.md`) that states OneStep setup must not be copied into `AGENTS.md`, `CLAUDE.md` or any tracked file. The user asked to connect the project.

## Expected and observed

Expected: connecting a project with personal, local-only OneStep use leaves tracked team files unchanged, or offers a local-only mode, and `--check` can confirm such a connection.

Observed (AI): `link_project.py <project>` reported "5 files updated". It appended the `onestep:checkout` block to the tracked `AGENTS.md` and `CLAUDE.md`, created an untracked `GEMINI.md`, and created `.onestep/` (with its own `.gitignore` for `checkout.local.json`). `--check` then passed. At the user's request the AI restored `AGENTS.md` and `CLAUDE.md` and added `/.onestep/` and `/GEMINI.md` to `.git/info/exclude`. After that, `--check` fails with "Connection differs from this checkout. Rerun the same command without --check.", although the pointer file is intact and OneStep still loads through the personal file.

Impact: in a shared repository the connection either leaves team instruction diffs that can be committed by accident, or, once reverted to respect the project rule, can no longer be verified by `--check`. Rerunning the command as the error suggests would reapply the unwanted edits.

## Evidence and suspected cause

- `link_project.py` line 145 fixes `entry_files = ["AGENTS.md", "CLAUDE.md", "GEMINI.md"]`; lines 149-153 merge the rule into each, and lines 165-167 make `--check` fail when any of them lacks the block.
- There is no option for a local or Git-excluded entry file (`--help` lists only `--register` and `--check`).
- The user instruction "Connect this project" was followed as written; the conflict comes from the project's local rule, not from a deviation.
- Not checked: Codex or Gemini sessions in this project after the revert.

## Suggested improvement

Add a local-only mode (for example `--local`) that writes the rule into a Git-excluded entry file such as `CLAUDE.local.md` or `AGENTS.override.md`, adds created files to `.git/info/exclude`, and makes `--check` accept that layout. Alternatively, detect tracked entry files and ask before editing them. Check: in a repository with tracked `AGENTS.md`/`CLAUDE.md`, a local-mode link leaves `git status` showing no tracked changes and `--check` exits 0.

## Review and verification

2026-11-27: [Personal linking](../docs/linked-projects.md#personal-connection-in-a-git-worktree) stores the binding in private Git metadata. The registered startup rule directs agents to this mode for personal use or protected team files. The [CLI regression](../portable/test_link_project.py) failed against the earlier linker at its unrecognized `--local` option. With the updated linker, ordinary and local checks passed, another installation changed zero files, Git status stayed clean with three tracked team instructions, and an existing uncommitted edit survived. A second worktree had its own binding. A Codex startup prompt generated in an isolated user profile contained both the personal discovery rule and the team instruction. A fresh agent followed that prompt through the marker to the checkout's agent and Scout and used the team label. Claude Code and Gemini CLI user instruction files were checked for the discovery rule; their live sessions were not exercised. Maintainer review is pending.

### Native CLI sessions on 2026-11-27

Claude Code 2.1.215 and Gemini CLI 0.28.2 each started fresh headless processes with isolated user profiles, three independently generated labels (team, agent, Scout), and separate registration and personal checkouts. A deterministic loopback responder observed the actual CLI model inputs and requested native file reads. It selected the checkout for the last two reads from the marker's returned contents. The tracked team instruction's SHA-256 matched before and after every run, and Git status stayed clean.

| Host and configuration | Observed native behavior |
| --- | --- |
| Claude Code, native `Read`, no additional directory | Startup included the registered rule and team label. The three native reads returned the private marker, the marked agent instructions and the marked Scout instructions. |
| Gemini CLI, default `read_file` | Startup included both instructions. The tool rejected `.git/onestep-local.json` as ignored. Permitting the Git read alone exposed a second refusal because the checkout was outside the workspace. |
| Gemini CLI, bounded fixture exception | In the fixture's private `.git/info/exclude`, the rules `!/.git/`, `/.git/*` and `!/.git/onestep-local.json` were applied in order. The session included the private checkout via `--include-directories`. With the normal Git filter enabled the intended three reads succeeded, and a control read of `.git/config` was still rejected. The temporary rules were restored. |

The current linker does not configure those Gemini exceptions. A successful `--local --check` alone therefore cannot establish default Gemini read access. These tests exercise real startup inputs and file tools. The local responder selected the actions, so they do not measure whether the hosted Claude or Gemini models autonomously choose the same reads.

### Gemini personal startup fix and native recheck · 2026-11-27

The registered `onestep-personal` user extension now loads the live agent and Scout documents through a Gemini `SessionStart` hook. The earlier file-filter experiment describes the pre-fix behavior. The registration procedure, migration and scope are in [the personal connection guide](../docs/linked-projects.md#personal-connection-in-a-git-worktree).

In Gemini CLI 0.28.2 a fresh headless process used an isolated registered profile, the default Git filter and no additional workspace directory. The bootstrap and bound checkouts were distinct. After creating the personal marker, both bound documents were edited. The first outgoing model request, captured at a loopback endpoint, contained the team label and both complete revised documents (compared after decoding Gemini's hook-context HTML escaping and normalizing newlines). No model-issued file calls or responder-supplied document text were involved. A second fresh process in an unlinked clone of the same team project received the team label and neither personal document. In both cases the tracked team file's SHA-256 was identical before and after and Git status stayed clean. The captures verify native startup and delivery to the model input. Model inference was simulated locally.

The [linker regressions](../portable/test_link_project.py) also exercise subdirectory startup, checkout freshness, a nested unlinked repository, marker removal and missing Gemini hook configuration.
