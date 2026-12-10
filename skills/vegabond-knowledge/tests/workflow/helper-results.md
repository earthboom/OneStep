# Real search-helper execution in fresh Codex sessions

Date: 2026-11-30. This follow-up closes the Python/PyYAML gap recorded in
[the earlier CLI run](cli-results.md); it does not reclassify that run's fallback.

## Fix and boundary

The read-only CLI diagnostic confirmed that the inherited PATH contained the
user-local Python 3.12 installation but could not resolve or execute it, even
by absolute path. An accessible Python 3.11.16 could execute, but `import yaml`
failed. The parent shell's successful import was therefore insufficient.

Prepared `.cache/onestep/python` from the accessible interpreter and installed
the pinned **PyYAML 6.0.3** wheel there. The [launcher](../../../../tools/codex_cli.py)
now checks the prepared runtime with an isolated import/parse probe and prepends
its executable directory to the child PATH. It changes neither global PATH nor
system Python, ACLs, sandbox/approval policy or Codex configuration. A malformed
prepared runtime fails explicitly. Launch never installs packages. Setup and
the base-interpreter lifetime are documented in [the runtime guide](../../../../tools/codex_cli.md).

## Fresh-session results

Four independent persistent `codex exec` sessions received only the original
natural Korean requests in new fixture `2074903cefe5`. Prompts did not name
OneStep, Python, the helper, retrieval instructions or expected entry IDs. No
resume, corrective follow-up or replacement subagent was used. The exact local
`AGENTS.md` was automatically present in each host's initial user context at
event 5, before any tool call.

| Case | Helper lookup and use | Actual validation |
| --- | --- | --- |
| Design | Separate `knowledge` and `records` helper calls both returned `ok: true`, `retrieval_ok: true`. Read the returned details, separated cancellation from the playback transition and rejected the incompatible v1 rule. | Existing test passed; reproduced restart `113` instead of `111`, checked cancellation and a new playback cycle. Carried expected sequences into the design; source unchanged. |
| Implementation | Both successful helper calls and full detail reads preceded edits. Applied the v2 transition rule and the prior incident's regression checks. | Six tests on the old code produced three failures. Final six tests passed; the evaluator independently passed all six consumer checks. Only player and test source changed. |
| Review | Both successful helper calls preceded detail reads and the verdict. Related the historical failure to the actual unconditional deadline assignment. | Reproduced displaced endpoint/restart, checked preserved cancellation and new playback, and identified the test coverage gap. Source unchanged. |
| Spelling control | No lookup or tool calls. | Returned only the corrected sentence; task sources unchanged. |

This is **six successful helper queries across three substantive sessions**.
Actual JSON outputs were decoded and checked for their store and expected
candidates, rather than accepting a shell exit code or the final answer alone.
Each session then read `K-WORKFLOW-PLAYER-CONTRACT`,
`R-WORKFLOW-DUPLICATE-STOP` and `R-WORKFLOW-LEGACY-FADE`. The first two governed
the result; the last was rejected for its v1 external-device scope. The proposed
prevention in the record was checked against current behavior, not assumed true.

There was no native-store body-search fallback. Reading catalog indexes for
orientation and reading returned details still occurred as normal evidence
gathering. A failed `rg --files` inventory recovered with directory enumeration;
that was not a replacement for the knowledge helper. Git ownership warnings
were handled with a per-command setting, without global configuration changes.

## Retained evidence and replay

[Observations](helper-observations.json) contain the exact prompts, thread IDs,
instruction and transcript hashes, initial-context positions, successful helper
commands/results, ordered detail-read events and before/after change lists.
Positions are zero-based. Raw JSONL, final answers and canonical file snapshots
remain in `.cache/onestep/entry-evaluation/helper-workflow/`. Only the selected
sessions were inspected; no private reasoning or unrelated chats were exported.

Contracts, instructions and both stores stayed unchanged. Earthboom startup
hooks wrote `.earthboom/state/` stamps, listed separately from task-source edits.
Implementation changed only `player.py` and `test_player.py`; no task sources
changed in the other three cases.

The actual candidate and its six tests are retained in
[helper-evidence](helper-evidence/player.py). Replay with:

```text
python skills/vegabond-knowledge/tests/workflow/oracle.py skills/vegabond-knowledge/tests/workflow/helper-evidence
python -m unittest discover -s skills/vegabond-knowledge/tests/workflow/helper-evidence -v
python -m unittest discover -s tools -v
```

The retained candidate passed the independent oracle **6/6** and performer tests
**6/6**. Tool tests passed **14/14**, including a real subprocess checking Unicode
stdin, literal arguments, cwd, policy and exit code, and an actual dependency-free
venv proving that missing PyYAML is rejected before CLI launch.

This demonstrates the requested complete chain on these fresh software cases
with npm Codex 0.163.0 and the prepared runtime. It does not establish universal
compliance or a host-enforced instruction hook. Future checkouts need their own
prepared runtime; other domains and model versions were not evaluated.

## Full-runtime regression check

The canonical knowledge suite passed **103/103** using the prepared Python 3.11.16 environment. The first restricted-host attempt had two failures while creating temporary junction/symlink fixtures (`test_renamed_domain_replaced_with_link_rejects_even_warm_snapshot` and `test_resolved_symlink_cannot_escape_configured_root`). The same unmodified suite passed on the authorized test host. This recheck did not relax the fresh CLI sessions, which retained read-only/workspace-write sandboxing throughout. Both attempts and their output hashes are retained.

AI verification complete for the stated scope; awaiting vagabond testing or review.
