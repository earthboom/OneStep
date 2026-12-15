# Compare each decision clause with its original requirement

- Date 2026-12-14
- OneStep version 18577d19 with local decision table generation
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

An internally consistent table could omit an exception at quantity 5, drop a fee condition that happened to hold on every sample, or interpret less than 10 as at most 10. The old case planner proceeded without reading the attached text. An independent comparison should identify the sentence, block unsupported interpretations and distinguish impossible inputs from actual return values.

## Change and verification

The [reader](../tools/requirement_text.py) derives a draft from the source document, argument names and scalar types. It compares clause structure and reports a distinguishing input where possible. The [example](../benchmarks/examples/member-policy.json) binds the [Korean original](../benchmarks/examples/member-policy.txt). The [guide](../agents/references/checking-evidence.md#verify-a-decision-table-against-natural-language) describes extraction, exception priority, strict scope and source digest checks. The first integration test exposed an untracked evidence document missing from the inventory. The inventory now recognizes a matched untracked source while retaining the tracked-change gate.

[Source tests](../tools/test_requirement_text.py) check source edits, missing clauses, ambiguity, example generation, mutation replay and dependent work. A changed threshold distinguished VIP at 10 and an omitted exception distinguished VIP at 5. The [benchmark](../benchmarks/test_source_review.py) replayed six conditions three times per language on both ZIPs. The updated tool matched all six valid cases and blocked all 30 negative cases. See [data](../benchmarks/results/2026-12-14-source-review.json) and [chart](../benchmarks/results/2026-12-14-source-review.png). Both packaged examples and 27 extracted tests passed. Eight typed tests hit Git initialization errors after a combined suite. Both groups passed in fresh processes.

K-CODE-ACCEPTANCE-GLOSSARY informed the inclusive boundary check. K-CODE-DESIGN-VALIDATION-EVIDENCE and R-CODE-UE-EVIDENCE-PROXY informed the baseline and the missing predicate with unchanged output. Engine-specific workflows, external unbound sources and the unrelated brief-order incident were excluded.

## Limits

The reviewed wording, argument mapping and source authority remain human inputs. The synthetic Korean and English cases exercise supported sentences only. Structural comparison may reject equivalent rewrites. No claim is made about arbitrary prose or requirements outside the supplied file. Awaiting independent review.
