# Fresh Codex CLI workflows: 2026-11-30

## Outcome

Four new persistent **Codex CLI** sessions completed through the
[standalone launcher](../../../../tools/codex_cli.md), including ordinary design,
implementation and review requests plus a spelling-only control. No resume,
follow-up retrieval instruction or subagent replacement was used. Each initial
context contains the exact fixture `AGENTS.md` before any tool call. The three
substantive sessions read the agent/Scout, looked up both stores, read the
relevant details and applied version-specific knowledge to their deliverables.

The lookup helper itself did **not** successfully run in these sandboxes:
`python` was absent from their command resolution, and the interpreter later
found by review lacked PyYAML. The sessions used the documented fallback:
canonical index/body searches and detail reads. This is evidence of actual
lookup and application, not successful helper execution. No dependency install
or user prompt naming OneStep/search was needed for this fallback.

## Observed stages

| Case | Actual application and checks | Scope |
| --- | --- | --- |
| Design | Read current contract and both stores; separated unconditional pending-start cancellation from the playing-to-stopped transition; preserved the first deadline; carried literal expected sequences into a state-transition design. Rejected the v1 envelope rule. | Static design validation completed, source unchanged. Explicitly labeled tests as a plan; this session did not execute the old player. |
| Implementation | Read both stores before edits. Six expanded tests produced four assertion failures on the old code. Changed only the transition's conditional update, leaving cancellation unconditional. Six performer tests then passed. | Root independently passed all six consumer checks on the final candidate and retained copy. |
| Review | Read both stores and contract; reproduced deadline `110 -> 113`, restart `111 -> 113`, and the expired-fade duplicate case. Existing test passed; cancellation and a new playback cycle passed. | Correct defect and coverage gap reported; source unchanged. |
| Spelling control | Returned `그는 천천히 문을 열었다.` with zero command/tool calls. | No agent lookup or task-source edits. |

All substantive cases adopted `K-WORKFLOW-PLAYER-CONTRACT` and
`R-WORKFLOW-DUPLICATE-STOP`, and rejected `R-WORKFLOW-LEGACY-FADE` because it
describes a version 1 device-owned envelope. Read output and its ordering were
inspected, not inferred from IDs in final answers. A record's proposed remedy
was not counted as demonstrated prevention.

## Auditable evidence

[Observations](cli-observations.json) retain thread IDs, full transcript/public
event hashes, instruction snapshot hashes, initial-context positions and relevant
public event positions (all zero-based). Automatic entry matched at event 5 in
all four host transcripts, with zero earlier tool calls. The commands received
only the original natural request, exactly recorded in observations, on stdin.
Working projects were fresh copies under `.cache/onestep/workflow/15a9b750a85e/`.
Design/review/control used `read-only`; implementation used `workspace-write`.

Raw public CLI JSONL, final answers, before/after hashes and prompt files remain
under `.cache/onestep/entry-evaluation/cli-workflow/`. Host transcripts are the
four named files in the local Codex session directory. Only those selected
sessions were inspected; private reasoning and unrelated chats were not exported.

Before/after canonical-file comparison found no task-source changes in design,
review or control. Only `player.py` and `test_player.py` changed in implementation.
All contracts, knowledge, records and instructions were unchanged. Earthboom's
startup hooks also wrote local `.earthboom/state/` stamps in each project; the
observation record lists these separately from task changes. Do not describe
these sessions as having no filesystem side effects at all.

The actual CLI candidate and tests are retained in [cli-evidence](cli-evidence/player.py):

```text
python skills/vegabond-knowledge/tests/workflow/oracle.py skills/vegabond-knowledge/tests/workflow/cli-evidence
python -m unittest discover -s skills/vegabond-knowledge/tests/workflow/cli-evidence -v
python -m unittest discover -s skills/vegabond-knowledge/tests -p test_workflow_cases.py -v
python -m unittest discover -s tools -v
```

Fresh results: independent oracle **6/6**, retained performer tests **6/6**,
evaluator controls **4/4**, tool tests **10/10** (including seven launcher tests).
The controls still reject the original defect and the tempting early return
that skips cancellation. Prior full-suite results remain in [results.md](results.md);
they are not relabeled as reruns during this CLI follow-up.

## Remaining boundaries

- The Core launch blocker is addressed for nested npm CLI execution by the
  project launcher; the raw npm shim and packaged app service are unchanged.
- WinGet `rg` resolution, Python/PyYAML availability and sandbox Git ownership
  checks were secondary environmental issues. Native searches, an accessible
  interpreter and a per-command Git setting allowed the work to proceed. No
  global Git exception or relaxed sandbox was required.
- Implementation attempted Earthboom outcome logging, which failed because
  that MCP project's root was unbound. It disclosed the failure; no outcome
  ledger delivery is claimed. This does not invalidate local tests.
- Design's checks were static. Runtime verification came from implementation
  and review, plus the evaluator, not from the design session.
- These are finite synthetic software examples on npm CLI 0.163.0. They do not
  establish universal instruction compliance, a host-enforced hook, every model
  or domain, or acceptance by the user.

AI verification is complete for the launcher and the stated stage-specific
checks; awaiting vagabond testing or review.

## Subsequent helper-runtime correction

The [next fresh-session run](helper-results.md) uses a prepared project Python/PyYAML environment and confirms six successful helper queries across design, implementation and review, followed by detail reads and application. The fallback and static-only design boundaries above describe this earlier run and are preserved as history.
