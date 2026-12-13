# Match newly generated task types and multiple results in one process

- Date 2026-12-13
- OneStep version 31af9c94 with local dynamic launch verification
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows MSVC and C# hosts or workers with reviewed probes

## Expected and observed

The earlier checker keyed work by PID and required a finite list of cases. A second begin event in one real worker was blocked as duplicate arguments. A PID cannot disambiguate two outstanding requests, and the actual answer alone cannot establish an expected result for an unseen type.

## Correction and evidence

The [guide](../agents/references/checking-evidence.md#verify-runtime-task-types-and-multiple-tasks-per-process) describes a separate task contract. The [observer](../tools/child_trace.py) captures assignment, received input and completion. The [checker](../tools/task_evidence.py) binds a run-wide ID to its producer, executable and consumer PID. The [runner](../tools/run_evidence.py) explicitly invokes a reviewed reference implementation on task IDs, types and inputs only. The audit checks the bound request, oracle source, run and answers without invoking the reference again.

The [ZIP trials](../benchmarks/results/2026-12-13-runtime-tasks.json) and [chart](../benchmarks/results/2026-12-13-runtime-tasks.png) cover six conditions repeated three times per compiler. Twelve normal or new-type scenarios passed. Twelve swapped answers or changed inputs failed. Twelve unknown rules or missing completions blocked. Six fresh runs of retained images switched from scale/3 and scale/4 to scale/7 and scale/8. All host outputs were OK. The [integration tests](../tools/test_task_evidence.py) also exercise SDK apphosts, multiple tasks in a child with a DLL, overlapping thread activity, generated IDs, Unicode, partial oracle replies, mixed records, stale source and prerequisite gating.

K-CODE-CONCURRENCY-LIFETIMES informed separate task and process lifetimes. K-CODE-DESIGN-VALIDATION-EVIDENCE informed testing interleaving and reversed completion. R-CODE-UE-EVIDENCE-PROXY and K-CODE-CHANGE-TESTS informed the independent reference and same-output controls. K-CODE-MAINTAINABILITY-EVIDENCE informed keeping the prior launch contract intact. Engine-specific instrumentation and unbound source projects were excluded.

## Limits

The reference runs with local privileges and must be reviewed. Unknown semantics require an independent rule. Completely unreported tasks, individual DLL calls per task and external effects need additional evidence. Awaiting independent review.
