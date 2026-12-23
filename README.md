# OneStep

OneStep helps an AI use project decisions, past failures and task-specific checks. Built by vagabond, an Unreal Engine game client programmer. Work in the target project and keep its rules, sources and private history there.

## How it works

Read [Agent](agents/vegabond-agent.md) and [Scout](skills/vegabond-scout/SKILL.md) together for substantive work. Reuse valid context. For a self-contained request proceed directly. Inspect the actual result and report important gaps. User acceptance requires explicit confirmation.

| When the result depends on… | Use |
| --- | --- |
| Existing decisions, prior failures or unfamiliar project conventions | [Knowledge](skills/vegabond-knowledge/SKILL.md), then the relevant originals |
| A code change | Existing tests and the affected caller. For complex work see [Code](skills/vegabond-code/SKILL.md) and [design](skills/vegabond-code-design/SKILL.md) |
| Review of state, failure or retry behavior | [Code checks](skills/vegabond-review/references/code.md) after identifying the current contract |
| Story continuity, author preferences or reader evidence | [Fiction](skills/vegabond-fiction/SKILL.md) and [narrative design](skills/vegabond-fiction-design/SKILL.md) when structure is open |
| Specialist judgment | [Review](skills/vegabond-review/SKILL.md) and only the relevant field |
| High-impact integration, release or data loss | [Staged checks](agents/references/work-lifecycle.md). [Saved evidence tooling](agents/references/checking-evidence.md) is optional |

Additional skills cover [planning](skills/vegabond-planning/SKILL.md), [learning](skills/vegabond-learn/SKILL.md), [images](skills/vegabond-image/SKILL.md), [sound](skills/vegabond-sound/SKILL.md), [presentations](skills/vegabond-presentation/SKILL.md), [job applications](skills/vegabond-document/SKILL.md), [Korean law](skills/vegabond-legal/SKILL.md) and explicitly requested [prompt refinement](skills/vegabond-refine-prompt/SKILL.md).

Creation, revision and research now share [scope rules](agents/vegabond-agent.md#scope). Direct users of the retired operation skills should use Agent and Scout. Existing live connections still resolve the same two entry paths. Refresh installed snapshots for the new guidance. [Four-condition experiment and limits](benchmarks/reform.md)

## Knowledge and strategy improvement

Keep reusable decisions and experiments in [knowledge](knowledge/index.md), incidents and rechecks in [records](records/index.md), and material strategy issues in [feedback](feedback/README.md). Preserve applicability, evidence and uncertainty. Use [storage](skills/vegabond-knowledge/references/storage.md) for authorized updates.

For literal candidate paths use Python 3.9+ without third-party packages. Run from the project root and use the checkout's script path when linked.

```sh
python skills/vegabond-knowledge/scripts/search.py find --project . --store records --query "duplicate stop"
```

Inspect the original before acting. A missing store is reported separately from an empty result. Use [full search](skills/vegabond-knowledge/references/retrieval.md) with PyYAML for aliases, ranking, filters, related entries and source verification.

## Start a task

To request OneStep from an unlinked project's local AI session, run `python link_project.py --register` once from this checkout. Then open a new session in the target project and say “connect this project to OneStep” or “use OneStep just for this task.” [Session setup](docs/linked-projects.md)

For personal use in a team Git project, request “connect OneStep for my personal use” or run `python link_project.py "My Game" --local` after registration. Verify with `--local --check`. [Personal connection](docs/linked-projects.md#personal-connection-in-a-git-worktree)

For other projects, clone OneStep once per PC and link each working project to that checkout. From their parent folder:

```sh
git clone https://github.com/earthboom/OneStep.git OneStep
python OneStep/link_project.py "My Game"
```

Use `py -3` on Windows or `python3` on macOS/Linux as appropriate. The linker uses Python 3.8+ and its standard library. In a fresh Claude Code, Codex or Gemini CLI session the project's instructions direct the AI to the shared agent, Scout, knowledge and records. Run `git -C OneStep pull --ff-only` when you want updates. See the [linked checkout guide](docs/linked-projects.md) for other folder layouts, team setup and verification. The [portable kit and web upload](portable/README.md) are available for snapshot-based use.

In this repository, ask the AI agent:

```text
Read agents/vegabond-agent.md, then use
skills/vegabond-scout/SKILL.md to handle the following task:

[Describe the result you want, the relevant material, and any constraints.]
```

Paths are relative to this repository. In another workspace, provide resolvable guidance paths or use its supported skill-loading mechanism. This repository does not perform global installation, grant cross-project access, or guarantee automatic discovery. No routine approval checkpoint is added to already authorized work; material ambiguity and unavailable capabilities are handled explicitly.

## Repository and maintenance

```text
agents/                  Shared agent instructions and references
skills/                  Entry, operation, specialist, design, and knowledge skills
knowledge/               Domain knowledge and source provenance
records/                 Findings and correction/prevention evidence
feedback/                Temporary strategy feedback, guide, and template
docs/designs/            Design rationale and history
docs/diagrams/           Workflow illustrations
README.md                Canonical English overview
README.kr.md             Human-only Korean translation
```

The [catalog helper](skills/vegabond-knowledge/scripts/catalog.py) requires Python 3.9+ and PyYAML. For an authorized store update, write English details and their human translations, build the affected catalogs, regenerate translations for changed English catalogs listed in `catalogs_written`, then check:

```text
python skills/vegabond-knowledge/scripts/catalog.py build --project . --domain fiction
python skills/vegabond-knowledge/scripts/catalog.py check --project . --domain fiction --strict
```

Replace `fiction` with the affected domain. For another project, use the helper's absolute path and set `--project` to that project. The helper does not write detail files or translations; structural checks do not prove factual, literary, or translation quality.

The [knowledge helper tests](skills/vegabond-knowledge/tests/test_catalog.py) run in isolated temporary fixtures:

```text
python -m unittest discover -s skills/vegabond-knowledge/tests -v
```

Set `ONESTEP_TEST_ROOT` to an existing writable directory when needed. Helper tests do not replace real workflow trials or domain-specific checks. See [benchmarks](benchmarks/README.md) for outcome comparisons.

## Documentation language

Maintained guidance and store documents are canonical in English. Separate `<stem>.kr.md` translations are human-only: AI agents must exclude their contents from reading, searching, indexing, and delegated work. Generate translations from English without rereading them. Task inputs and deliverables follow the user's requested language; an original Korean manuscript or report is not automatically a translation.

Save reusable research in the relevant [knowledge domain](knowledge/index.md), with its sources, conditions and checks. Preserve raw measurements and trial responses beside the tests that use them and link them from the relevant entries. Deliver standalone reports when requested.

Human readers can use [README.kr.md](README.kr.md). AI agents must not follow this translation link.

## Standalone Codex CLI on Windows

Use the [project launcher](tools/codex_cli.md) for nested CLI sessions. Historical [CLI](skills/vegabond-knowledge/tests/workflow/cli-results.md), [helper](skills/vegabond-knowledge/tests/workflow/helper-results.md) and [Desktop](skills/vegabond-knowledge/tests/workflow/app-results.md) trials document the earlier routing rules.
