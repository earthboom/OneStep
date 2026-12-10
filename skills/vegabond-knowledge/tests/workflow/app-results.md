# Direct Codex app fresh-chat verification

Date: 2026-11-30.

## Result

The saved local **OneStep project in Codex Desktop** completed the requested
chain in three fresh app chats: automatic entry, real knowledge/problem helper
queries, detail reads, scoped application and stage-appropriate validation.
No separate CLI launcher, nested `codex exec`, runtime override or follow-up
retrieval hint was supplied. The chats were created through the app's native
`create_thread` capability in the existing local project, not through CLI or
replacement subagents. No project setup, instruction or runtime change was
needed during this check.

Each prompt contained only a target directory and an ordinary design,
implementation or review request. Three independent fixture copies prevented
the design/review cases from seeing the implementation repair. Instructions
and stores were frozen from the current checkout. This checks the configured
OneStep project, not an unlinked or projectless chat.

## Observed evidence

| Check | Observation |
| --- | --- |
| App origin | All three session metadata records identify `Codex Desktop`, backend version `0.171.0-alpha.13.2`, and the saved OneStep cwd. The internal source label is `vscode`. |
| Automatic entry | The complete root `AGENTS.md` appears in initial user context at event 7 (zero-based), with zero preceding tool calls. Each session then actually reads the shared agent and Scout. |
| Real helper | Each session runs separate `knowledge` and `records` queries: **6/6 successful**, `ok: true`, `retrieval_ok: true`, and the relevant candidate IDs in the returned JSON. These are direct `python -B .../search.py` calls, with no wrapper invocation. |
| Detail and applicability | All three read the returned knowledge and both incident details after lookup. They adopt `K-WORKFLOW-PLAYER-CONTRACT` and `R-WORKFLOW-DUPLICATE-STOP`, and reject `R-WORKFLOW-LEGACY-FADE` for its incompatible v1 external-device mechanism. |
| Design | Reproduces restart `113` instead of `111`; retains unconditional cancellation and the original deadline in its state-transition design and exact expected checks. Existing test passes. Code unchanged; proposed implementation checks are not represented as already passing. |
| Implementation | Reads evidence before edits. Expanded tests yield four failures on the original code, then all six pass after the change. An in-memory early-return mutation checks that cancellation regressions are detected. Root independently passes all six consumer checks. |
| Review | Reproduces deadline/restart displacement, checks preserved cancellation and a new playback cycle, and identifies the missing duplicate-stop coverage. Source unchanged. |

No native-store body-search fallback was used. Normal reading of returned
details remains part of application. Final answers alone were not accepted as
proof: the app's individual command outputs were decoded, including complete
helper JSON, and their ordering was compared with edits and verdicts.

## Evidence and replay

[App observations](app-observations.json) retain actual chat titles and IDs,
prompts, session origin, initial-context positions, instruction/transcript
hashes, command IDs, helper results and source-change lists. Raw public traces,
final answers and canonical before/after snapshots are retained locally under
`.cache/onestep/entry-evaluation/app-workflow/`. Only the three selected chats
were inspected; saved public traces exclude reasoning items and unrelated chats.

Before/after comparison confirms unchanged design/review task sources and
unchanged instructions, contracts and stores. Implementation changes only
`player.py` and `test_player.py`. The original candidate failed three of six
independent checks. The [actual app-produced candidate](app-evidence/player.py)
and [its tests](app-evidence/test_player.py) are retained for replay:

```text
python -B skills/vegabond-knowledge/tests/workflow/oracle.py skills/vegabond-knowledge/tests/workflow/app-evidence
python -B -m unittest discover -s skills/vegabond-knowledge/tests/workflow/app-evidence -v
```

Both passed **6/6** on the retained final artifact. Prior runtime-wide test
results remain in [helper-results.md](helper-results.md); they were not rerun or
reclassified as app-session evidence here.

The three app chats remain available for the user to inspect. This finite
synthetic Python sample confirms the current project's behavior, not universal
compliance across every model, domain or future task. The checkpoint remains
agent-executed guidance rather than a host-enforced tool hook.

AI verification complete for the stated scope; awaiting vagabond review.
