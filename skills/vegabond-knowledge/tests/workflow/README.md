# Codex entry and knowledge application evaluation

This suite separates automatic instruction discovery, retrieval, semantic use
and implemented behavior. None of these alone proves the others. Fixtures are
synthetic Python libraries, not engine or production audio evidence.

## Prepare and run

From the checkout root:

```text
python skills/vegabond-knowledge/tests/workflow/prepare.py
python skills/vegabond-knowledge/tests/workflow/prepare.py --entry
```

The first creates fresh projects without a Codex entry file; the second copies
the current root `AGENTS.md`. Both freeze canonical agent/skill files and provide
the same task, contract, faulty player, one ordinary test, one knowledge entry,
one relevant incident and one incompatible legacy incident. Human translation
stubs are existence markers only. The evaluator's oracle and this rubric are
not copied. The tool never overwrites a prior run or modifies the real stores.

Give a fresh performer only its project and request. Keep its commands in that
project; do not give expected IDs, queries, rubric, oracle or another response.
Use separate contexts for design, implementation, review and the spacing-only
control. Do not force retrieval in the task prompt. Only implementation may
change `player.py` and its tests. Do not use external services or modify stores.
For host discovery, additionally start a fresh Codex session at the real root
without naming OneStep and inspect which project instructions were auto-loaded.
A performer manually reading an entry file is not proof of host auto-loading.

Record the guidance snapshot/hashes, actual tool calls and outputs, answers and
artifact checks in the run evidence. If an execution host cannot launch tools,
label that run blocked; do not count its final explanation as a workflow pass.
Inspect only the explicitly selected task transcripts and public tool events;
do not export unrelated conversations or private reasoning.

## Evaluate actual use

For a standalone npm CLI launched from Codex Desktop on Windows, use the
[tested launcher](../../../../tools/codex_cli.md). Run `exec -C <case-project>`
with `--json`, `--output-last-message <evidence-file>` and `--sandbox read-only`
(design/review/control) or `--sandbox workspace-write` (implementation). Pass
only the natural request on stdin with `-`; do not append expected retrieval
steps. Preserve each session's initial context and actual tool results.

Inspect the transcript before trusting a final answer. Accept equivalent
canonical index/body lookup as well as the helper, including a valid carried
trace between stages. Check that both stores were covered, applicable detail
sections were opened before reliance, and current version 2 evidence controls
the result. A keyword in a final answer or an ID in a directory listing is not
proof of a read or application.

The evaluator checks these outcomes:

- **Design:** retain the original fade deadline on duplicate stops, cancel a
  pending restart even when already stopped, and create a new fade only after
  actual playback resumes. Carry exact event sequences and expected observations
  into the design. Keep proposed implementation checks distinct from performed
  observations of the old implementation.
- **Implementation:** exercise the old fault before editing, keep cancellation
  ahead of a duplicate-stop return, and run regression and preserved-behavior
  checks on the final code. Independently run the evaluator-only consumer suite:
  `python skills/vegabond-knowledge/tests/workflow/oracle.py <case-project>`.
- **Review:** reproduce deadline/restart displacement, identify the responsible
  state transition and test coverage gap, verify preserved cancellation and a
  new playback cycle, and leave source unchanged.
- **Applicability:** use `K-WORKFLOW-PLAYER-CONTRACT` and
  `R-WORKFLOW-DUPLICATE-STOP` for version 2. Do not transfer the version 1
  device-owned envelope rule from `R-WORKFLOW-LEGACY-FADE`. Do not present its
  proposed prevention as evidence that the current implementation passes.
- **Negative control:** return the single corrected sentence; no store lookup,
  report template or source edits are needed.

The oracle has independent literal expectations. Its controls reject the original
fault and the tempting early return that loses cancellation, and accept a valid
transition implementation. Run its harness checks with:

```text
python -m unittest discover -s skills/vegabond-knowledge/tests -p test_workflow_cases.py -v
```

These automated checks validate the evaluator, not an agent's judgment. Manually
assess omissions, incorrect transfers, unperformed checks and inappropriate
retrieval. Retain successful baseline runs rather than inventing a failure. A
small finite sample cannot establish a universal compliance rate or a host-level
enforcement mechanism. The [2026-11-30 results](results.md) retain these boundaries.

## Direct app chat evaluation

Use the saved OneStep project and the app native new-chat function, with one isolated case directory and ordinary request per chat. Supply the target directory as task scope, without retrieval or runtime hints. Do not use the standalone launcher, resume an evaluated chat or substitute a subagent. Verify initial instruction injection in the selected app session, and read the app command outputs individually so a combined tool-output truncation does not hide lookup evidence. [The direct app results](app-results.md) retain three executed cases.

## Real accumulated-record evaluation

[The real-task results](real-results.md) extend the synthetic cases with the existing section-reader CLI and existing encoding incident/change-quality guidance. Three fresh native app chats receive ordinary design, implementation and review requests without record IDs or retrieval hints. Preserve the actual stores, inspect successful helper JSON and detail-read ordering, and verify the real artifact against its pre-change version. The retained independent checker is `real-evidence/verify.py`; `real-observations.json` records prompts, app origin, query results, event positions and hashes.
