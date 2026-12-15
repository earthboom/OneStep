# Distinguish changed decision boundaries from other simultaneous edits

- Date 2026-12-14
- OneStep version 1d217a81 with local risk exploration
- Scout, Revise, Code Design, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

The [previous paired run](../benchmarks/results/2026-12-14-exploration.json) delayed detection of a Gamma defect when Beta and Gamma changed together. Beta had waited three times and ran first. Its added guard also changed behavior on negative inputs, so a passing test at 9 and 10 did not establish equivalence. Distinguish changed comparisons and their consumers without granting a test exemption.

## Change and verification

[Structural analysis](../tools/semantic_risk.py) compares Python syntax and conservative lexical signals against a Git revision, a pinned baseline or compatible local observations. The [scheduler](../tools/verification_schedule.py) exposes scope, credit and downstream reach. Only a recovered original observation can contribute historical similarity. The [guide](../agents/references/checking-evidence.md#assess-changed-behavior-and-downstream-impact) and [tests](../tools/test_semantic_risk.py) cover changed versus added limits, duplicate comparisons, separate operands and scopes, lexical limitations, hidden source values, propagation, evidence binding and mandatory replay after layout edits.

K-CODE-CHANGE-TESTS and K-CODE-MAINTAINABILITY-EVIDENCE guided behavioral controls and separating structural evidence from proof of equivalence. K-CODE-DEPENDENCY-DIRECTION guided unique downstream reach across a diamond. K-CODE-PERFORMANCE-MEASUREMENT informed equal-work paired runs. R-CODE-UE-EVIDENCE-PROXY and R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed the passing baseline and actual descendant block. Engine-specific refactoring and external processing were outside the scope.

The [benchmark](../benchmarks/test_adaptive.py) used the same extracted ZIP and frozen training history for five conditions and three paired repetitions each. All 15 pairs agreed on outcomes, blocked checks, trial counts and mutations. In the simultaneous Gamma fault the median first detection time fell from 424.32 to 89.72 ms. Reversing the fault to Beta preserved first position (86.99 and 84.55 ms). All 12 faulty structural runs selected the faulty test first. The first policy draft escalated incidental edits and failed the existing safe controls. Narrowing automatic escalation to decision, boundary and exception changes restored all 24 controls. The guide, 120 packaged checks, 19 distribution tests, 64 policy and evidence tests and 66 benchmark checks passed. A subsequent repeat exposed a fixture restoration error after the reversed fault. Discarded that measurement, restored exact provider bytes between cases and reran the affected benchmark plus all 15 pairs with changed-module assertions. See [data](../benchmarks/results/2026-12-14-semantic-risk.json) and [chart](../benchmarks/results/2026-12-14-semantic-risk.png).

## Limits

The weights are scheduling assumptions. Input structure does not prove intent or business criticality. Equal declared costs and synthetic Python faults do not predict production performance. Compiled code has file-level lexical analysis only. Independent review pending.
