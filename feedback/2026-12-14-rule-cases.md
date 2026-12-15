# Derive missing regression cases from explicit requirements

- Date 2026-12-14
- OneStep version 18577d19
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12, MSVC and .NET Framework

## Observed and expected behavior

Three typed examples checked VIP at 9 and 11 and a guest at 10. The prior generator could not supply the missing VIP case at 10. A reviewed rule with a numeric threshold, membership and tag constraints should determine that expectation independently. An excluded combination should remain unavailable to resolve a surviving change.

## Change and evidence

The [planner](../tools/requirement_cases.py) compares a bounded decision grid with declared examples and rejects missing answers, conflicting expectations and inconsistent constraints. [The sample](../benchmarks/examples/member-prices.json) generates 18 additions from 28 candidates after 7 exclusions and 3 supplied examples. An initial design treated every seed as a new threshold. Keeping seeds separate from threshold expansion removed six redundant cases. The [tests](../tools/test_requirement_cases.py) check repeated planning, real replay, rejection and downstream blocking. The [guide](../agents/references/checking-evidence.md#generate-missing-combinations-from-requirements) describes the input format.

The [benchmark](../benchmarks/test_requirement_cases.py) replaced < with <= at 10. The prior ZIP used typed examples. The new ZIP adds a decision table. Each ZIP ran three languages, three conditions and three repetitions. All nine missing cases now distinguish the mutation. Nine explicit exclusions kept completion blocked and nine strong callers produced no duplicate export. See [raw results](../benchmarks/results/2026-12-14-requirement-cases.json) and [chart](../benchmarks/results/2026-12-14-requirement-cases.png). All 12 new tests passed on the extracted tools. Eight prior typed tests initially encountered Git initialization failures and passed when repeated separately.

K-CODE-DESIGN-VALIDATION-EVIDENCE informed the baseline and reversal. K-CODE-CONFIGURATION-POLICY informed explicit conflict handling. R-CODE-UE-EVIDENCE-PROXY informed the independent VIP and guest controls. Engine-specific workflows and unbound sources were excluded.

## Limits

The decision table must be reviewed against the original requirement. Missing is measured against supplied examples. The grid samples numeric intervals and cannot establish all possible behavior. The benchmark represents one synthetic change. Awaiting independent review.
