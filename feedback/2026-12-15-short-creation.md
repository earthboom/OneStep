# Feedback: Keep short creative work focused on the source

- Date: 2026-12-15
- OneStep version used: working checkout at 1d217a81, compared with the earlier [quality run](../benchmarks/quality.md) with guidance digest a851060b600f.
- Relevant instructions: agents/vegabond-agent.md, vegabond-scout, vegabond-create, vegabond-fiction, vegabond-review.
- Kind: suggestion
- Status: verifying
- Task context: A Korean 230–420 character scene continuation. Preserve the sister's connection to the map and use action and sensation.

## Expected and observed

Short creation should keep the source relationship visible while giving the writer room to choose how to show it. In the [seven-task comparison](../benchmarks/results/2026-12-15-output-quality.json), arm B passed two of three scene trials versus one of three in A. Two B trials produced 314 characters each. Trial 875211949a7f mentioned protecting the map but omitted the sister. Trial 476377dcaa7f connected her to a crease through touch. Both trials named the same nine guidance paths in shell reads.

## Evidence and suspected cause

The local audit matched the frozen plan digest and all 63 execution, event and answer digests. For each of these two trials the nine guidance reads returned 82,210 characters out of 84,284 characters of total command output. The task-file read returned 903. These are lengths of logged output, not token estimates or proof of attention. The agent and fiction instructions changed after that run. A single synthetic case and one AI judge cannot establish that long reads caused an omission or that a shorter path would improve prose.

## Suggested improvement

For a short continuation with settled context, combine existing instructions around one scene decision. Start with the actual scene and the relationship that gives the decision weight. Read only the relevant craft sections. Preserve viewpoint, continuity and the requested form. Expand when the underlying design is open. Compare whether the author keeps the passage, what they rewrite and why, alongside existing checks. Do not infer benefits from fewer reads alone.

## Review and verification

The working agent and Scout now let short prose with settled facts, purpose and voice use local review. The writer starts from the source, carries the relationship through a scene decision and reads the result as the recipient. Open design, uncertainty with consequences and specialist work still expand. The code review and function-change checks are unchanged.

In the [matched run](../benchmarks/results/2026-12-15-outcome-focus.json), three trials per version passed 3/3 notices and 2/3 scenes each. Both scene misses left the sister unidentified. One revised notice narrowed tickets to airline tickets without support, outside the fixed checks. The revised instructions led all six prose trials to the local reference. Average total input fell 19.2% and uncached input fell 21.1% across prose, though uncached input rose 39.9% for notices. Results depend on cache reuse. One AI reviewer and these cases cannot establish a prose quality gain.

Review passed 1/3 before and 2/3 after. Two baseline sessions could not launch Python. One revised answer exceeded 550 characters including link paths. Independent execution confirmed both partial writes despite the passing supplied test. Runtime discovery confounds the comparison.

K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed the comparison of read commands, final answers and actual execution. K-CODE-DESIGN-DELIVERY-SCOPE and K-CODE-AI-CHANGE-QUALITY informed the preserved review checks and extracted package tests. K-PLAN-EXPERIMENT-DECISION informed the fixed trial count and the tie on prose. R-FIC-N2-ARC-SCOPE-20261120 concerns long-form fiction and did not set this task's criteria. Independent author review remains open.

## Craft revision

Create now works back from a moment of use. Revise preserves what works and compares the same moment across drafts. Review checks what someone can infer with only the delivered material. Short prose keeps that judgment inside local review. No new stage or form was introduced.

The [paired examples](../benchmarks/results/2026-12-15-craft.json) use one AI reviewer. K-FIC-CRAFT-REVISION (Applied procedure) and K-FIC-EVALUATION (Make findings reviewable) informed the comparison of the gesture, the relationship and the cost at the latch. R-FIC-N2-REFERENT-20261106 informed the check for who made the promise. Its original fictional setting does not govern this task.

The new comparison is separate from the earlier routing trial. Both versions passed 6/6 original prose checks in the first comparison. The first revision disclosed the notification duplicate window more clearly in one design pair. Neither prose nor the design sample establishes a general gain. The gallery task exposed a missed explicit skill request. The local opening now clarifies that explicitly named skills apply.

In seven separate follow-up runs the gallery returned both operation guides and asked whether people choosing the same picture had different reasons. Prose passed 5/6, with mean input of 117,002 tokens including cache versus 114,025 at baseline. Cache and run order affect costs. The final version still narrowed a ticket to a transport ticket in one notice outside the rubric. In one scene it left the promise recipient unnamed and pulled the thread instead of the latch. K-CODE-AGENT-INSTRUCTION-AUDIT informed checking actual guide output. K-PLAN-EXPERIMENT-DECISION informed stopping with mixed evidence. Keep the issue open for author judgment.

Two illustrative repairs in the original language follow. These are editorial examples, excluded from scoring.

- Notice — “확정된 티켓은 계속 유효합니다.”
- Scene — “언니와 새끼손가락을 걸고 지도를 지키겠다고 한 날이 떠올랐다. 나는 지도를 한 팔에 끼고 붉은 실 끝을 더듬었다. 차가운 걸쇠를 움켜쥐고 당겼다.”
