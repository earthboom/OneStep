# Feedback: Knowledge lookup is skipped unless the entry instructions name the exact search command

- Date: 2026-11-20
- OneStep version used: commits up to 0d0053a (2026-11-20); exact commit per session unknown
- Relevant skills/instructions: skills/vegabond-scout/SKILL.md (Frame and classify, knowledge request), skills/vegabond-knowledge/SKILL.md (Find and synthesize)
- Kind: problem
- Status: verifying
- Task context: four checkouts of one game repository, each with its own local instructions that layer OneStep on team instructions; design, implementation, merge and research tasks

## Expected and observed

Expected: substantive tasks request a focused knowledge brief and search problem records by the planned action. Observed: where the local instructions named only the scout and knowledge skills, eight audited sessions (from about one hundred to over two thousand tool calls each) ran no search helper and accessed no knowledge path. Scout was read in most of them. Where the local instructions gave the exact helper command with `--store records`, every procedure session ran it and reported the consulted IDs.

## Evidence and suspected cause

Counts of main-thread tool inputs naming the helper or store paths (method: knowledge/code/K-CODE-AGENT-INSTRUCTION-AUDIT.md). Suspected cause: scout's "Request a focused brief from knowledge" reads as optional context gathering, and documents routed by the working project satisfy the agent's sense of an information step. Not confirmed by a controlled comparison in the same checkout.

## Suggested improvement

Give the concrete retrieval command in scout's information step or in the linked-project instruction block, including the records search by planned action, and ask for consulted IDs with adoption decisions in the report. Check: in a checkout with the revised block, a substantive task shows a helper call in the transcript and IDs in the report.

## Review and verification

2026-11-23: Scout now gives an executable records query, shows how to turn a scoped incident into a verification decision, and gives a spacing-only example where the input suffices.

Six fresh contexts ran the existing [request-to-application cases](../skills/vegabond-knowledge/tests/information-needs/evaluation.md) against the revised Scout. Their answers met the original [case criteria](../skills/vegabond-knowledge/tests/information-needs/rubric.json). In the provider swap, the performer consulted R-EVAL-BUSY and its incident source, withheld the earlier provider's retry rule, and proposed checking for duplicate charges after a lost response. In the spacing case, the performer returned the requested one-space change and reported comparing it with the supplied sentence. The other cases covered a queued callback, narrative disclosure, combat pacing and a retention claim.

These were synthetic tasks reviewed for the decisions in their answers. No before/after measurement in the original game checkouts or maintainer acceptance has been recorded.

A seventh fresh context used the current checkout for a fixed-forward camera test plan. It searched problem records by the planned reversal, opened R-CODE-UE-SPEED-REVERSE, and used the earlier failure to select a per-frame check of the actual camera position after lag relative to the capsule. This verifies selection of a relevant check. No Unreal runtime was run for this planning task.

2026-11-30: The OneStep checkout lacked a root Codex entry, while the global discovery rule only handled explicit OneStep requests. Added `AGENTS.md` and a shared knowledge-application checkpoint with scoped knowledge/problem queries, actual detail reads, applicability decisions, stage-specific application and handoff verification. A fresh Codex CLI transcript contains the exact entry in its initial context before any tools. Updated portable outputs include the checkpoint and now have an agent-guidance freshness regression test.

The [retained evaluation](../skills/vegabond-knowledge/tests/workflow/results.md) separates host discovery from three fresh app-subagent workflow cases. Direct transcript inspection confirms lookups, reads, application and checks; the implementation also passed an independent six-check oracle. Baseline subagents already passed, so no compliance-rate improvement is claimed. CLI workflow execution itself was blocked by a Core launch environment error; its successful context-loading probe is not runtime workflow evidence. The spelling-only control used no tools. Knowledge tests passed 103/103, retrieval cases 58/58, and portable/link tests 18/18 after rebuilding.

Keep this report in `verifying`: these are bounded synthetic software checks, not a new audit of the original game checkouts, universal enforcement or maintainer acceptance. Public tool-event positions and snapshot hashes, runnable inputs and the final candidate remain with the evaluation.

2026-11-30 CLI follow-up: the [standalone launcher](../tools/codex_cli.md) omits the Desktop-only registered-runtime selector in the npm CLI child while preserving sandbox and approval policy. Four real fresh CLI sessions loaded the exact entry before tools. The three substantive sessions used native knowledge/problem searches and detail reads after helper environment failures, then applied the scoped entries. Implementation reproduced four assertion failures, passed six tests after the fix, and passed the independent six-check oracle; review reproduced the defect without source edits. Design validation was static and explicitly left runtime tests as a plan. The [CLI evidence](../skills/vegabond-knowledge/tests/workflow/cli-results.md) records all boundaries, including an unrelated unbound Earthboom ledger attempt and host state-file writes. The earlier blocked runs are retained. Status remains verifying pending maintainer review.

2026-11-30 helper-runtime follow-up: the [project Python environment and launcher](../tools/codex_cli.md) fix the remaining interpreter/PyYAML gap without changing sandbox or approval policy. [Four new actual CLI sessions](../skills/vegabond-knowledge/tests/workflow/helper-results.md) received only ordinary task prompts. Each substantive session executed two successful helper queries (knowledge and records), opened returned details, adopted the v2 entries and rejected the v1 rule. No native-store body-search fallback occurred. Design now also reproduced the old defect. Implementation failed three regression tests before repair, then passed six performer tests and six independent checks. Review reproduced the defect without source changes. Initial-context evidence confirms automatic entry before tools; the spelling control used no tools. Prior failed/fallback runs remain historical evidence. Maintainer acceptance is still pending.

2026-11-30 direct app follow-up: [three fresh Codex Desktop chats](../skills/vegabond-knowledge/tests/workflow/app-results.md) were created in the saved local OneStep project through the app, with only ordinary tasks and isolated target directories. No standalone launcher or environment override was supplied. All three initial contexts contained the full root entry before tools, and all six knowledge/problem helper queries succeeded without native-body-search fallback. Detail reads preceded application; design/review reproduced the defect, and implementation passed six performer tests and six independent checks after four pre-fix failures. Sources/stores/instructions remained unchanged except the allowed implementation/test edits. Session origin, actual command IDs, ordered outputs and hashes are retained. No production change was needed for this check; maintainer acceptance remains pending.

2026-11-30 real-task app follow-up: [three more fresh app chats](../skills/vegabond-knowledge/tests/workflow/real-results.md) used the existing section-reader defect and unchanged real stores, without synthetic knowledge entries or retrieval hints. All eight helper queries succeeded; all three chats read and applied R-CODE-PY-ISOLATED-STDOUT-ENCODING and K-CODE-AI-CHANGE-QUALITY before their consequential work. Implementation reproduced the failure and repaired the actual CLI stdout/stderr encoding. Review exercised 15 additional CLI cases; independent actual-document checks passed 10/10, the full knowledge suite 107/107, and the rebuilt portable suite 18/18. All 245 canonical store files remained unchanged. Initial-context evidence confirms app entry before tools. This is one real task across three stages, not cross-domain enforcement; status remains verifying pending maintainer review.
