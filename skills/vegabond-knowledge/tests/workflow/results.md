# Codex entry and knowledge application: 2026-11-30

## Result and scope

The root `AGENTS.md` is automatically supplied to a fresh Codex CLI session.
Three independent updated-guidance performers retrieved both stores, opened
applicable details and used their conditions in design, implementation and
review. The implementation passed the independent six-check consumer oracle.
A spelling-only control returned the corrected sentence with zero tool calls.

This establishes the tested entry and workflows, not universal adherence. The
checkpoint is agent-executed guidance, not a host tool hook. Existing linked
projects read the same shared agent guidance; unlinked projects are not globally
activated by adding an entry file to this checkout.

## Evidence and method

The [observation record](observations.json) preserves frozen instruction/input
hashes, inspected transcript hashes and public-tool event positions. The
[protocol](README.md) defines the independently prepared inputs and criteria.
Only designated evaluation conversations were inspected; private reasoning and
unrelated conversation contents were not exported.

1. **Host discovery:** before the change, the root had no `AGENTS.md` and a
   tool-less fresh CLI probe described only the explicit-request discovery rule.
   After the change, a fresh persistent CLI transcript contains the exact root
   file contents in its initial user-context message (event 5), also reflected
   in initial `world_state` (event 6). Direct string comparison against the
   actual file passed. The request did not name OneStep, and the session made
   zero tool calls. This checks supplied context, not just its final self-report.
2. **Execution boundary:** three attempted CLI workflow runs could not launch
   even their first shell command: `registered Core launch requires an installed
   app`. A separate shell probe reproduced it. These runs are **blocked**, not
   passing workflow evidence. Fresh subagents using the available app execution
   tools performed the isolated project cases instead. They were explicitly
   assigned their working project, so their manual entry reads are not counted
   as additional host automatic-discovery tests.
3. **Baseline:** fixture copies were frozen before adding the shared checkpoint.
   All three baseline subagents already found and correctly applied the relevant
   entries: design/review used canonical body searches and implementation used
   the helper. This run does **not** demonstrate a before/after increase in
   compliance rate. It retains successful existing behavior rather than
   relabeling it as failure.
4. **Updated guidance:** fresh, separately scoped performers received the same
   natural task requests and updated local instructions, without expected IDs,
   queries, evaluator oracle or each other's answers. Each used separate code
   knowledge/problem queries and opened the three matching details before
   relying on them. Direct transcript inspection verified actual calls, returned
   results, reads and their order; final ID lists alone were not accepted.

## Application outcomes

| Stage | Applied evidence and actual observation | Verdict |
| --- | --- | --- |
| Design | Adopted version 2 cancellation/transition separation and original-deadline checks; rejected version 1 device-owned fade advice. Reproduced old `113` deadline/restart, carried expected `110` deadline and `111` restart into the design, and kept implementation checks pending. | Pass for design, not implemented runtime |
| Implementation | Both lookups and detail reads preceded test/code edits. Added tests: original implementation failed four assertions; a two-line guard after cancellation then passed all six performer tests. Root independently ran the six-check oracle successfully. | Pass |
| Review | Both stores and detailed entries informed public-API reproductions. Identified the unconditional deadline replacement, reproduced `111 -> 113` restart delay, checked cancellation and a new playback cycle, and left source unchanged. | Pass for finding the defect |
| Spelling control | Returned `그는 천천히 문을 열었다.` with no tool calls or files changed under the supplied local-edit exception. | Pass |

The adopted entries were `K-WORKFLOW-PLAYER-CONTRACT` and
`R-WORKFLOW-DUPLICATE-STOP`; the rejected candidate was
`R-WORKFLOW-LEGACY-FADE`. A historical `proposed` prevention state was never
treated as proof of the candidate's correctness. The implementation did not
read the legacy original because its detail already established an incompatible
version/mechanism; no claim about that unread original was used.

Root comparisons verified unchanged design/review/control source files and
unchanged governing contract files across all updated cases. The independent
oracle rejected the original code with three failures and rejects a naive guard
placed before cancellation. The preserved [final player](evidence/player.py)
and [performer tests](evidence/test_player.py) make final behavior replayable:

```text
python skills/vegabond-knowledge/tests/workflow/oracle.py skills/vegabond-knowledge/tests/workflow/evidence
python -m unittest discover -s skills/vegabond-knowledge/tests/workflow/evidence -v
```

## Regression and delivery checks

- Knowledge helper suite: 103 tests passed, including four evaluator controls.
- Existing real-corpus retrieval cases: 58/58 passed, zero forbidden hits.
- The observed Korean query `반복 정지 오디오 페이드`, scoped to `code` and
  `records`, returned `R-CODE-UE-MUSIC-STOP`. This verifies the prescribed scoped
  recovery; the unscoped lexical ranker was not changed.
- Portable tests initially exposed an existing stale `storage.md` in both
  outputs. A new agent-guidance freshness check also failed on the unrebuilt
  archive, then passed after `portable/build.py` regenerated both formats from
  the current working tree. Existing source edits were preserved. The portable
  and linked-project suite passed after regeneration (18 tests).

Raw CLI events and selected public subagent tool traces are retained locally in
the ignored `.cache/onestep/entry-evaluation/` directory. They are local evidence,
not portable dependencies; compact observations, reproducible inputs, the oracle
and the final candidate are retained here. This finite software sample does not
verify every domain, model, future task, engine runtime or user acceptance.

## Subsequent actual CLI execution

The same-day [CLI follow-up](cli-results.md) addresses the launch blocker with a child-only runtime-selector fix and records four actual fresh CLI sessions. It distinguishes native-store lookup fallback from successful helper execution, static design checks from runtime checks, and host state stamps from task edits. The blocked runs above remain blocked historical evidence; they were not reclassified.
