# Detect consequential operations when a verification definition omits risks

- Date 2026-12-14
- OneStep version 31af9c94 with local verification levels
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows, local saved checks and portable helpers

## Expected and observed

A mechanical label should not hide a production deployment or a permissions change. With an empty risk list, the original planner required no contrast for any of the 24 consequential cases in the [fixed set](../benchmarks/risk_cases.json). The normal gate could accept a constant success observation.

## Change and verification

[Scout](../skills/vegabond-scout/SKILL.md) traces the requested action to its concrete impact. The [detector](../tools/risk_detection.py) inspects declared paths, arguments and selected Korean and English operation and object phrases. It reports category and field. [The policy](../tools/verification_policy.py) raises verification and enforces a contrast across planning, execution, recovery and PASS. [The guide](../agents/references/checking-evidence.md#detect-undeclared-risks) describes the inputs and boundaries.

The first detector caught 9 of 12 consequential [additional phrasings](../benchmarks/risk_paraphrases.json). It missed deploying a version described as putting it online, removing every row and making a bucket publicly readable. All three became regression cases. The [final ZIP](../benchmarks/results/2026-12-14-risk-detection.json) matched 36 consequential and 36 safe labels on each of three runs. The [comparison](../benchmarks/results/2026-12-14-risk-detection.png) retains the initial misses. Recheck with `python benchmarks/test_risk_detection.py` and `python tools/test_verification_policy.py`. The latter covers verified contrasts, a stale prerequisite, preserving independent results, mixed intent and blocking before writes.

K-CODE-DESIGN-VALIDATION-EVIDENCE and K-CODE-CHANGE-TESTS informed paired changes in intent, evidence and prerequisites. K-CODE-MAINTAINABILITY-EVIDENCE supports testing impact over edit size. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH and R-CODE-UE-EVIDENCE-PROXY informed direct CLI reproduction and a passing baseline before mutations. Engine-specific release semantics and unbound project sources were excluded.

## Limits

Both sets informed the rules. Repetition measures deterministic behavior on these synthetic inputs. Neither set estimates production accuracy or model behavior. A match can be incidental, and unrepresented wording or effects outside the definition can be missed. Review actual code, permissions and destinations. Keep uncertain risks explicit. Awaiting independent review.
