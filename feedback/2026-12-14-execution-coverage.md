# Connect changed files to observed Python test execution

- Date 2026-12-14
- OneStep version 1bb016f6 with local changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Local Git working trees, Windows CPython 3.12 and the portable ZIP

## Expected and observed

A matching output and a declared file could satisfy verification even if the test never entered the changed function. Before the change all 15 trials with missing execution completed. A constant answer, importing without calling, skipping a one-line body, taking only one conditional path and running a different file each reproduced this three times.

## Correction and verification

[Planning and audit](../tools/execution_coverage.py) link executable changes to [observations](../tools/execution_trace.py) in the staged Python run. Valid passing checks may contribute complementary hits for the same file and content pair. Missing points block completion and dependent checks. Use the [guide](../agents/references/checking-evidence.md#verify-changed-python-execution) to inspect contributors and require measured coverage.

The [benchmark](../benchmarks/test_execution_coverage.py) repeated eight synthetic cases three times per version, with a fresh Git repository per repetition. The [data](../benchmarks/results/2026-12-14-execution-coverage.json) and [chart](../benchmarks/results/2026-12-14-execution-coverage.png) show 24 of 24 expected decisions on the rebuilt ZIP. It blocked all 15 incomplete runs, accepted full execution and a comment-only edit, and rejected wrong outputs. All 11 [integration tests](../tools/test_execution_coverage.py) passed on the extracted tools.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed behavior checks through callers and independent expected outputs. R-CODE-UE-EVIDENCE-PROXY informed working controls alongside negative cases. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed checking both runner and audit paths and recording unsupported cases. Engine procedures and external evidence were outside scope.

## Limits

The trusted probe observes selected lines, function entries and conditional edges. It cannot establish assertion quality or all paths. Child processes and compiled source lines have no probe here. Unmeasured changes can be blocked with `--require-execution-coverage`. Awaiting independent review.
