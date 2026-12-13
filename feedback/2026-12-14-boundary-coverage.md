# Check both decisions and adjacent integer values on changed conditions

- Date 2026-12-14
- OneStep version 1bb016f6 with local Python and compiled coverage work
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12, MSVC, .NET Framework and .NET SDK 11

## Expected and observed

Both sides of a comparison could run while skipping the exact threshold. A changed compiled line could even pass with just one outcome. Changing a price decision from n < 8 to n < 10 reproduced 24 false completions in 27 incomplete trials against the previous ZIP. All supplied inputs produced correct output. Python already blocked the three one-sided trials.

## Correction and evidence

[Planning and capture](../tools/boundary_coverage.py) require both outcomes and the three adjacent integer values for supported changed comparisons. Python joins plain integer bindings to observed jumps. Native and managed checks hash the original and instrumented sources separately and observe generated return lines using the same verified process tree. The checker credits valid passing runs for matching scopes. Optional boundary_cases pin the intended outcome to the specific check. See the [guide](../agents/references/checking-evidence.md#verify-changed-decisions-and-integer-boundaries).

The [benchmark](../benchmarks/test_boundary_coverage.py) replayed four input sets per language three times per ZIP. The [data](../benchmarks/results/2026-12-14-boundary-coverage.json) and [chart](../benchmarks/results/2026-12-14-boundary-coverage.png) show 36 expected decisions after the change. The 27 incomplete trials stayed open and all nine complete controls passed. The previous Python line-coverage controls now include the required adjacent values.

The [additional tests](../tools/test_boundary_coverage.py) cover independent expectations, equal-looking non-integers, stale or altered observations, short-circuit evaluation, separate checks, failed runs, managed DLLs, negative and reversed limits, SDK builds and reuse. The guide's example passed strict audit from the extracted kit.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed testing at the CLI and comparing identical output after an incorrect inclusive comparison. R-CODE-UE-EVIDENCE-PROXY informed contrasting actual hits against printed answers. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed separate source, collector and audit checks. Engine workflows, unrelated context incidents and unbound external sources were excluded.

## Limits

The benchmark covers one synthetic integer threshold. Complex expressions, non-integer thresholds and unrecognized constructs require separate review. Strict mode blocks reported measurement gaps. An instrumented test build is distinct from a release build. Reach alone cannot establish the business rule. Awaiting independent review.
