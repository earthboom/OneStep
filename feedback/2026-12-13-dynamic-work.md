# Bind variable worker launches to the arguments and results of each task

- Date 2026-12-13
- OneStep version 31af9c94 with local process tree evidence changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Reviewed Windows MSVC and C# workers, one task per process

## Expected and observed

Before this change a worker launched with unexpected arguments "wrong 999" passed when the host printed 42, the required DLL checkpoint fired and both processes exited successfully. A fixed launch count could not express selection at runtime. Matching aggregate results would still accept exchanged answers.

## Correction and checks

The [guide](../agents/references/checking-evidence.md#verify-dynamic-work) declares possible IDs, exact arguments, independent expected values, mandatory work and selection bounds. The [observer](../tools/child_trace.py) records prior dispatch, runtime arguments and a final value over the run channel. The [audit](../tools/work_evidence.py) joins observations by trace, parent, executable, ID and worker PID while preserving existing image, module and exit checks. Use the optional verified work listing only with trusted records and non-sensitive test data.

The [ZIP trials](../benchmarks/results/2026-12-13-dynamic-work.json) and [chart](../benchmarks/results/2026-12-13-dynamic-work.png) cover three repetitions per condition on Framework and MSVC. All 36 verdicts matched expectations. Twelve normal or reversed-order runs passed. Twelve split-argument or exchanged-result cases failed. Twelve omitted-result or duplicate-assignment cases blocked. All six variable schedules ran again with three tasks after two on the same builds. The [integration tests](../tools/test_work_evidence.py) include SDK workers, grandchildren, late dispatch, mixed records and dependency gating.

R-CODE-PS-STARTPROCESS-ARG-QUOTING informed exact receiver-side arrays including spaces and empty arguments. K-CODE-CONCURRENCY-LIFETIMES informed joining after job completion. K-CODE-UE-PIE-VERIFICATION and R-CODE-UE-EVIDENCE-PROXY informed verified consumers and event ordering. K-CODE-CHANGE-TESTS informed keeping the total and host output unchanged while exchanging two answers. Engine-only mechanisms and unbound project sources were excluded.

## Limits

Reviewed instrumentation must report actual results. This checks selection bounds and required IDs in a known catalog. The scheduler's decision among optional cases and independent side effects need separate validation. Awaiting independent review.
