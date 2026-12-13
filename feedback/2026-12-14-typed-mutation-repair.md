# Preserve argument order and types when strengthening a test

- Date 2026-12-14
- OneStep version 1bb016f6 with local mutation repair and coverage changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12, MSVC, .NET Framework and .NET SDK

## Expected and observed

A four-argument eligibility check missed the change from < to <= at 10. A single integer range could not describe the other arguments or the boolean answer. An ordinary Python list comparison could also accept a stored true replaced by 1.

## Correction and checks

The [generator](../tools/mutation_repair.py) accepts explicit typed examples separately from the single integer range form. A witness keeps all arguments in order. The runner verifies the declared input types, regenerates the source, checks the serialized cases with type distinctions and repeats each surviving edit between clean controls. See the [guide](../agents/references/checking-evidence.md#use-several-arguments-or-different-data-types).

The [benchmark](../benchmarks/test_typed_mutation.py) uses the same ordinary callers on both ZIPs. Only the updated ZIP enables the new typed rule. A guest case at 10 deliberately lacks the VIP witness. Three repetitions per language and condition confirmed 9 new detections, 9 blocked gaps and no duplicate exports in 9 existing detections. See the [results](../benchmarks/results/2026-12-14-typed-mutation.json) and [chart](../benchmarks/results/2026-12-14-typed-mutation.png).

[Tests](../tools/test_typed_repair.py) cover argument order, exact element types, rejected contracts, evidence changes, integer limits and UTF-8 comparisons using independent bytes in MSVC and both C# toolchains. The extracted Python guide example produced the full VIP witness. Standalone generated callers at eight parameters and 64 examples passed on Python, MSVC and Framework C#.

K-CODE-DATA-INVARIANTS informed type checks at input and audit. K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed CLI regression and preservation checks. R-CODE-UE-EVIDENCE-PROXY informed the alternate member and independent byte controls. Engine internals and PowerShell Start-Process quoting were outside the JSON and direct subprocess workflow.

## Limits

Reviewed examples do not imply an answer for another combination. Support is limited to positional parameters, four scalar types and homogeneous one-dimensional arrays. Numeric equality is exact. The synthetic comparison cannot establish general defect detection rates. Awaiting independent review.
