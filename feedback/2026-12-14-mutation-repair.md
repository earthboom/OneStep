# Turn surviving mutations into repeatable regression tests

- Date 2026-12-14
- OneStep version 1bb016f6 with local mutation and coverage changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12, MSVC, .NET Framework and .NET SDK

## Expected and observed

The prior mutation gate correctly blocked a caller that executed 9, 10 and 11 but ignored a wrong price at 10. Even with an independent price schedule, deriving and checking a new test was manual. Copying the current answer would risk preserving an implementation defect.

## Correction and checks

[Regression generation](../tools/mutation_repair.py) samples a reviewed integer rule only after an original survivor. The [runner](../tools/run_evidence.py) replays it in fresh copies with two unmodified controls and two attempts per surviving edit. The [audit](../tools/mutation_evidence.py) reconstructs the caller, checks identities, compares the failing inputs and preserves unresolved cases. A useful test is exported separately. See the [guide](../agents/references/checking-evidence.md#strengthen-tests-for-surviving-mutations).

The [benchmark](../benchmarks/test_mutation_repair.py) ran Python, C++ and C# three times per condition on each extracted ZIP. All 9 repairable cases now distinguish < from <= at 10. All 9 missing expectations stayed blocked. No duplicate was generated in 9 existing detections. The [data](../benchmarks/results/2026-12-14-mutation-repair.json) and [chart](../benchmarks/results/2026-12-14-mutation-repair.png) describe one synthetic change.

All 11 [regression tests](../tools/test_mutation_repair.py) passed locally and on extracted tools. Checks included conflicting rules, runtime failure, incomplete coverage, reused or altered evidence, SDK compilation, standalone rerun and prerequisite gating. The packaged guide commands and exported digest were checked separately.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed public CLI tests, independent expectations and replay of a known wrong version. R-CODE-UE-EVIDENCE-PROXY informed the equally covered callers and the deliberately missing boundary expectation. Engine workflows and unrelated external sources were excluded.

## Limits

The feature requires an explicit declaration and output path. Source labels cannot establish the authority of a rule. Sampled ranges do not prove arbitrary behavior. Use pure functions with one integer input and one integer result. The exported file requires review before integration. Awaiting independent review.
