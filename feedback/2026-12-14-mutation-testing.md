# Verify that passing tests detect changes in behavior

- Date 2026-12-14
- OneStep version 1bb016f6 with local execution and boundary coverage work
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12, MSVC, .NET Framework and .NET SDK 11

## Expected and observed

A caller can exercise both branches and all three adjacent integers, ignore the result and print the expected answer. The previous ZIP accepted all nine such trials, just as it accepted all nine callers that used the result. Both groups had correct output and complete execution coverage on the original source.

## Correction and evidence

[Mutation evidence](../tools/mutation_evidence.py) plans one change per fresh copy of selected production files. The explicit runner checks the original before and after replay and repeats candidate kills. Output mismatches and entry-script assertions distinguish test failures from timeouts, compilation errors and unrelated crashes. Survivors and inconclusive trials keep completion and dependent work open. The [guide](../agents/references/checking-evidence.md#test-whether-the-tests-detect-defects) describes the declaration, replay permissions, operator subset, scoring and limits.

The [benchmark](../benchmarks/test_mutation.py) substituted <= for < at 10 with inputs 9, 10 and 11. Each language and caller combination ran three times per ZIP in separate repositories. The new ZIP rejected all nine weak callers and accepted all nine distinguishing callers. See the [data](../benchmarks/results/2026-12-14-mutation-testing.json) and [chart](../benchmarks/results/2026-12-14-mutation-testing.png). These are decision counts on a single synthetic operator.

All 16 [new tests](../tools/test_mutation_evidence.py) passed locally and against the extracted tools. They include comparison, logic, call, return and exception changes, negative controls, invalid builds, replay binding, SDK builds and a managed DLL. An initial short-circuit case lacked a branch and inline assertions were misclassified. Adding the missing input and checking the caller's syntax fixed both. The [saved example tests](../tools/test_check_evidence.py) now read their two named sections. All 31 passed again. The ZIP's new documented example also passed.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed testing through the public CLI and using a known broken variant. R-CODE-UE-EVIDENCE-PROXY informed the equally covered controls and deliberately wrong comparison. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed separate checks for missing records and actual replay. Engine-specific workflows and external projects were excluded.

## Limits

Use only repeatable local tests. Copies cannot isolate external side effects. Explicit task and child declarations are excluded. Equivalent mutants need review. The score covers selected sites only. Awaiting independent review.
