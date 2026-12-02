# Use one Git checkout across projects

## Request OneStep from another session

After cloning OneStep, run `python3 link_project.py --register` from its checkout once per PC (Windows: `py -3 link_project.py --register`). This adds a short discovery rule with this checkout's path to your user instructions for Codex, Claude Code and Gemini CLI. Open a new local session in any project. You can then ask in your own words:

- “Connect this project to OneStep and use it to review the combat system.” The agent runs the linker against the current project, checks the binding and starts the requested work in the same session. Future sessions in that project also use OneStep.
- “Use OneStep just for this review.” The agent reads the shared agent and Scout for this task. The project's configuration stays as it was.
- “Connect OneStep for my personal use in this project” (“이 프로젝트에 개인용으로 연결해줘”). The agent uses `--local`. It also selects personal use when project rules reserve instructions for the team, or an unqualified connection request would change Git-tracked team instructions. A direct CLI invocation on a new project without `--local` keeps the existing shared setup behavior.

Use `--register --check` to verify the user instructions. After moving the checkout, rerun registration from its new location. A session that was already open can start immediately if given the full checkout path and the desired action. Web chats use the source connection described below.

## Personal connection in a Git worktree

Run these commands from the OneStep checkout. Run the first command when first setting up discovery or updating an older registration.

```sh
python3 link_project.py --register
python3 link_project.py "/path/to/team-project" --local
python3 link_project.py "/path/to/team-project" --local --check
```

Registration updates user instructions for Codex, Claude Code and Gemini CLI. The personal link stores the checkout path in `onestep-local.json` inside the project's private Git directory. Find it with `git rev-parse --absolute-git-dir` from that worktree. Team instruction files, existing edits and the Git index are preserved. Each additional worktree or clone gets its own binding.

For Gemini CLI, registration also installs the `onestep-personal` user extension. Its `SessionStart` hook reads the bound checkout's current `agents/vegabond-agent.md` and `skills/vegabond-scout/SKILL.md` and supplies both documents in the first model input alongside the team's own instructions. Start `gemini` normally. Git ignore exceptions and `--include-directories` are unnecessary for these two documents. The hook uses the Python interpreter and linker from registration, including when another OneStep checkout supplies the documents. Update an older registration once with `--register`. Existing valid personal markers take effect in new sessions. In an unlinked worktree the hook supplies no context. Explicitly disabling extensions or hooks in Gemini also disables this startup path.

Plain `--check` recognizes an existing personal binding. Use `--local --check` to require that mode. Setup and verification name the registered hosts and flag any missing startup rules. A personal link works for the listed registered hosts. Use `--register --check` to verify all three user configurations. An existing managed team link can coexist when it points to the same checkout. A different shared checkout or portable kit is reported as a conflict before any personal write. After moving OneStep, run `--local` again with its new linker. To stop personal use in a worktree, remove just its private `onestep-local.json`. Any team setup then applies normally.

## Shared connection

Clone OneStep once in a convenient folder. For each existing game, novel or document project, run the linker from the checkout. These examples start in the parent folder:

```sh
git clone https://github.com/earthboom/OneStep.git OneStep
python3 OneStep/link_project.py "My Game"
python3 OneStep/link_project.py "My Novel"
python3 OneStep/link_project.py "My Game" --check
```

On Windows use `py -3` in place of `python3`. The target can also be an absolute path on another drive. The setup command and Gemini personal startup hook use Python 3.8+. Open a new AI session in the working project after setup, with read access to the checkout.

The linker merges a marked block into `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and a nonempty `AGENTS.override.md` if present. When using a custom instruction filename, append the same marked block there. It replaces the original, unedited ZIP instructions in these files. If you customized the old ZIP rule, merge it with the new block in your editor to eliminate conflicting paths.

Each new substantive task starts with the shared agent and Scout and reads the relevant skills. For game tasks the AI consults the local project's sources, then the checkout's game/code indexes and problem records. For example, ask “Why can a component stop short of its easing endpoint? Look up TVector::Equals and cite the incident ID.” Verify the file read and the returned ID, `R-CODE-UE-TRANSFORM-TOLERANCE`. The working project owns its deliverables and private data.

**On another PC**, share the instruction files and `.onestep/.gitignore` in the working project's Git repository. The machine-specific path in `.onestep/checkout.local.json` is ignored. With the two repositories beside each other and the checkout named `OneStep`, the shared instructions resolve `../OneStep` immediately. For any other layout, or after moving the checkout, run its linker again. `--check` tests the active binding and instruction blocks without writing files.

**Existing shared links in Gemini CLI.** Once the registered checkout has the updated linker, open a new Gemini session. The startup hook recognizes the OneStep block in the project's `GEMINI.md` and resolves the same checkout as the shared instructions above, including in projects without Git. It includes the live agent and Scout documents alongside the team's Gemini instructions. Existing projects need no relinking. From a subdirectory the hook searches upward and stops at the nearest Git root. A personal marker at a project root takes precedence over its shared link.

For shared and personal links, if the project's `GEMINI.md` links directly to its root `AGENTS.md` (for example, `[team rules](./AGENTS.md)`), the hook includes that file's full text in the first model request. Other documents linked from `AGENTS.md` can be read as needed.

**To update all connected projects**, run `git -C OneStep pull --ff-only` from the parent folder. Start a fresh task/session to read the new files. The linker uses the checkout as it exists on disk, including local edits. Other PCs receive commits published to their Git remote.

**Web chats** need a source they can access. In ChatGPT with GitHub access, authorize this repository and instruct the project to read `agents/vegabond-agent.md` and `skills/vegabond-scout/SKILL.md` from it. Alternatively, upload `portable/OneStep-Web.txt` to a ChatGPT project or Gemini Gem and replace it when you update. [Web setup](../portable/README.md) · [ChatGPT GitHub access](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt)

To check whether Claude Code and Codex produce changes that satisfy the same caller contracts, use the [development quality comparison](examples/development/agent-parity/README.md). It includes a local edit, an ownership decision and a follow-up on the submitted code.
