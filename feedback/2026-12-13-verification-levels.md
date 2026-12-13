# Select verification from impact and dependencies

- Date 2026-12-13
- OneStep version 31af9c94 with local checkpoint recovery
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Local Windows verification, saved proofs and trusted runs

## Expected and observed

A small release-sensitive edit should retain its distinguishing check. The original checker accepted a current snapshot of a fixed success string with a spelling scope and a release risk. It reported completion with no issues. The route guidance did not translate those facts into an evidence requirement.

## Correction and verification

[Scout](../skills/vegabond-scout/SKILL.md) assigns direct, focused or expanded verification as part of routing. The [policy](../tools/verification_policy.py) selects per ID from declared facts and audited results. [The guide](../agents/references/checking-evidence.md#select-verification-depth) separates scenario selection from enforced comparisons. A declared consequential risk or cross-system scope requires a contrast on PASS or a named controlled prerequisite. Execution and recovery preflight check this too.

The [public command tests](../tools/test_verification_policy.py) start from an accepted local comparison. They reverse risk, contrast, dependency, validity and recovery conditions, including a changed target with an unaffected sibling. [Packaged results](../benchmarks/results/2026-12-13-verification-levels.json) and the [chart](../benchmarks/results/2026-12-13-verification-levels.png) cover nine cases repeated three times in fresh directories. All 27 matched their expectations.

K-CODE-DESIGN-DELIVERY-SCOPE and K-CODE-MAINTAINABILITY-EVIDENCE informed the choice of impact and actual dependencies over raw size. K-CODE-DESIGN-VALIDATION-EVIDENCE, K-CODE-CHANGE-TESTS and R-CODE-UE-EVIDENCE-PROXY informed baseline, reversal and preservation checks. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed comparison of route guidance and the actual command before concluding a gap. Engine-specific evidence and unbound project sources were excluded.

## Limits

The checker cannot discover omitted business risks, verify semantic relevance of a control or guarantee an agent follows the guidance. The trials measure tool behavior. They do not measure model accuracy or token savings. Awaiting independent review.
