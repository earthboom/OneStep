# Final answer and source comparison · 2026-12-15

The [shared completion rule](../agents/vegabond-agent.md#completion-evidence-for-any-deliverable) now asks for a two-way check of the final deliverable on every route. Locate required relationships, conditions, exceptions and reasons. Then check which source supports each added factual restriction or promise. Preserve authorized invention and paraphrase. Count the actual message after edits, including links and notes. No extra tool call or written checklist is required.

The [earlier comparison](quality.md) found four invented ticket types, four missing family relationships and one dispatch answer with an unexplained tie and excess length. Rechecking the nine old notices against the new specificity criterion exposed the four previously unpenalized additions. The five generic notices still meet that criterion. Previous scores remain unchanged.

## Paired pilot

[Detailed judgments](results/2026-12-15-intent.json) · [Runner](intent.py) · [Review tool](check_intent.py) · [New cases](intent.json)

| Shared guide | Passed | Checks | Mean total tokens | Mean uncached input | Mean seconds |
|---|---:|---:|---:|---:|---:|
| 1d217a81 | 6/6 | 25/25 | 142,736.5 | 14,894.8 | 60.31 |
| Revised | 6/6 | 25/25 | 156,032.5 | 13,902.7 | 62.67 |

No quality gain demonstrated. New input fell 6.7%, total tokens rose 9.3% and mean elapsed time rose 2.36 seconds. Each task ran once per guide. Caching, concurrency and model variation limit interpretation. Keep the check inside the existing review. Do not infer a speedup or add mandatory tools from these figures.

The same gpt-6-sol model received the earlier C setup, including a current tip and archived record, for each task. Only the English agent guide differed within each pair. Old and new alternated first position. Three pairs could run concurrently. The shared guide appeared in public command output in all twelve sessions. One combined command printed it before a Git ownership error. This establishes exposure, not compliance.

The original notice, story and dispatch were joined by a domestic flight notice requiring the precise product, a story tying a grandfather's promise to the physical cost of rescue, and an application notice with an edit cutoff and no product subtype. The plan fixed criteria before execution. One AI evaluator scored final messages by random ID with arm labels withheld. Wording can reveal treatment. Observable actions may convey meaning. These ratings do not automate natural language understanding.

## Recheck

Use the [benchmark prerequisites](README.md). Run `python -B benchmarks/intent.py` to prepare fixtures. Only `--live` spends quota for twelve sessions. The baseline Git object must be available. For a completed run, use `python -B benchmarks/check_intent.py <folder>` to review answers without arm labels. In a private JSON object, map each ID to one bit per printed criterion in order (1 means satisfied), a space and a short sanitized reason. Pass `--ratings <file>` to audit snapshots, events and scores. Public results exclude answer text and local paths.

K-CODE-AI-CHANGE-QUALITY and K-PLAN-EXPERIMENT-DECISION guided the matched baseline and reversal controls. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed checking the actual command output. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed checking sources before labeling unsupported detail. Engine and Claude-specific mechanisms were excluded. The checker rejected altered requests, extra files, changed criteria, missing and duplicate trials and a mismatched plan digest. Recheck with harder independent tasks before claiming a repeatable benefit.
