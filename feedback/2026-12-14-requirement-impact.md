# Compare complete policies and recover affected consumers after changes

- Date 2026-12-14
- OneStep version 18577d19 with local single-document readiness changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

The single-source tool accepted both a policy allowing quantities below 10 and a design rejecting quantities at or above 11 with a default of allow. Each is complete on its own. Their defaults disagree at 10. Checking the design in isolation also lost the design-to-test path when a parent requirement was removed. Agreement between current documents alone cannot establish that old checks are current.

## Change and verification

The [guide](../agents/references/checking-evidence.md#compare-requirement-documents-and-trace-changes) uses explicit bindings and a previous reviewed snapshot. In a disposable copy of the [example](../benchmarks/examples/access.json) and its text files, save a baseline with requirement_impact.py and change the design threshold to 11. Compare against the baseline, then change the policy threshold too. The first run blocks dependent work. The second finds changed behavior at 10 even after agreement is restored. Source checks now bind every reviewed file during execution.

The [benchmark](../benchmarks/test_requirement_impact.py) compared seven bilingual revisions three times per ZIP. The earlier per-document checks passed all 12 conflicting cases. The new comparison detected all 12 and traced all 18 changed or deleted cases without including the independent policy. See [data](../benchmarks/results/2026-12-14-requirement-impact.json) and [chart](../benchmarks/results/2026-12-14-requirement-impact.png). A regression test exposed early rejection of an empty revision. It now reports all removals and blocks. All 53 packaged requirement tests and the guide replay passed.

K-CODE-DEPENDENCY-DIRECTION informed the separate before and after paths. K-CODE-CHANGE-TESTS informed the threshold substitution and unchanged control. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed the distinction between removed and unverified sources. Engine-specific details and dependency selection were inapplicable.

## Limits

The comparison needs explicitly linked complete specifications with corresponding arguments. Review targets are declared identifiers. The snapshot checksum detects damage but cannot authenticate intent. The impact analysis plans rechecks without executing them. Awaiting independent review.
