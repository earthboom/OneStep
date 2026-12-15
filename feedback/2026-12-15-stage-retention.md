# Feedback: Validate nullable priority keys across handoffs

- Date: 2026-12-15
- OneStep version used: 1d217a81 plus working instructions captured in benchmarks/results/2026-12-15-retention.json
- Relevant skills/instructions: agents/vegabond-agent.md, agents/references/stage-trace.md
- Kind: suggestion
- Status: verifying
- Task context: A Korean dispatch query with urgent jobs first and owner deduplication. Only instruction excerpts were tested.

## Expected and observed

Under the interpretation that only 1 is urgent, a missing priority flag and 0 should compete by score. All six model queries passed the predeclared fixtures. One of three with the handoff paragraph failed an additional nullable-priority check. This is an AI observation.

## Evidence and suspected cause

See [the diagnostic](../benchmarks/results/2026-12-15-retention-diagnostic.json). SQLite ranked NULL after 0 for a descending boolean expression, returning 2, 3, 5 instead of 1, 2, 4. The original fixtures did not mix these flag values. The added check was exploratory and cannot establish an instruction effect. No full stage gate was run.

## Suggested improvement

For the next unseen case, define missing-value semantics explicitly and test a rank reversal before and after deduplication. Compare final behavior alongside text retention.

## Review and verification

The dispatch example now explicitly equates NULL with 0. The [semantic replay test](../tools/test_semantic_replay.py) runs all six reviewed queries with two anchors and four extra probes. Five pass. The prior failing query passes the anchors and their rotation, then returns [3, 2] instead of [3, 1] and [6, 5] instead of [6, 4]. The contrasts with urgent=1 pass. The [guide](../agents/references/stage-trace.md) explains review, execution and audit. This tests new inputs on recorded queries. It does not remeasure the guidance effect on fresh model sessions. Pending independent review.
