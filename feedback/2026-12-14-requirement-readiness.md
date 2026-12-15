# Detect inconsistent requirements before implementation

- Date 2026-12-14
- OneStep version 18577d19 with local source comparison changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

For integer x, y and z from 0 through 10, allow when 0 < x < y and deny when y < z < 10. Deny by default. The previous extractor generated a draft despite conflicting results at (1, 2, 3). A source check should show the two sentences and a distinguishing input before a test or implementation is written. A partial correction must leave dependent work blocked.

## Change and verification

The [check](../tools/requirement_readiness.py) considers orderings between linked arguments within each numeric interval. It diagnoses gaps, ambiguity and conflicts before extraction. The [workflow](../agents/references/work-lifecycle.md#resolve-requirement-defects-before-implementation) calls for resolving intent from an authority and repeating the review. Run `python tools/requirement_readiness.py benchmarks/examples/quantity-review.json quantity --original` to reproduce a conflict at 10, no answer at 15 and imprecise wording. Omit the last flag to replay three illustrative decisions against the unchanged text.

The [benchmark](../benchmarks/test_readiness.py) ran five cases in Korean and English three times per ZIP. The earlier tool blocked 18 of 24 faulty inputs. It missed all six ordering conflicts. The update classified and blocked all 24 and passed all six controls. See the [data](../benchmarks/results/2026-12-14-readiness.json) and [chart](../benchmarks/results/2026-12-14-readiness.png). All 42 requirement tests passed on the extracted tools after correcting the location of a repeated default. Both CLI examples were replayed from the package.

K-CODE-ACCEPTANCE-GLOSSARY informed boundary checks. K-CODE-ACTIVE-DESIGN-REVIEW informed the separating input and controlling decision. R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed the nonzero exit and dependency tests. Unrelated external sources and branch handling details were excluded.

## Limits

Only supported sentences and declared domains are covered. Checks above 65,536 representative inputs stop. The tool cannot authenticate the basis for a decision or prevent writes outside this workflow. Awaiting independent review.
