# Order verification by risk and cost while preserving prerequisites

- Date 2026-12-14
- OneStep version 18577d19 with local selective verification
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

A topological traversal can delay a fast, consequential failure until several long independent checks finish. Changing priority must preserve the selected obligations and distinguish a failed control from an unattempted downstream check. A time target must never grant permission to skip work.

## Change and verification

The [scheduler](../tools/verification_schedule.py) supplies serial guidance for the ordinary audit and orders the [local runner](../tools/selective_recheck.py) from declared risks, detected operations, controls and compatible pinned observations. Required controls are refreshed. Dispatch reserves resources and waits for prerequisite success. The [guide](../agents/references/checking-evidence.md#schedule-checks-by-risk-and-cost) describes the objective, estimates and restrictions. [Tests](../tools/test_verification_schedule.py) compare small serial orders with exhaustive enumeration and check real overlap, incompatible evidence, budget overflow and control failures. The first standard audit assertion compared text with bytes. The corrected assertion and the full affected suite passed. The extracted ZIP passed its guide example and 99 related tests.

The [benchmark](../benchmarks/test_schedule.py) rotates three strategies across two scenarios, three times per scenario, using the same pinned warm evidence and five local tests with fixed synthetic delays. All 18 outcomes, attempted checks and blocked descendants matched expectations. Switching a strict boundary to inclusive failed the controlled check on all nine faulty runs. Median time from dispatch to first failure was 618.59 ms in declared order, 80.26 ms in optimized serial order and 90.42 ms with two workers. For the passing scenario, median wall time including planning and startup fell from 1175.38 to 789.89 ms with two workers. See [data](../benchmarks/results/2026-12-14-schedule.json) and [chart](../benchmarks/results/2026-12-14-schedule.png).

K-CODE-PERFORMANCE-MEASUREMENT informed rotated inputs and separate clocks. K-CODE-CONCURRENCY-LIFETIMES informed joining workers before rescanning. K-CODE-DEPENDENCY-DIRECTION and R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed prerequisite ordering and failure propagation. R-CODE-UE-EVIDENCE-PROXY informed the actual fault and independent expected outcome. GPU, engine and external account checks are outside the local runner.

## Limits

Weights are assumptions. Exact optimization covers serial suites with at most 12 selected checks and fixed predicted durations. The portfolio for larger or parallel suites may miss better orders. The benchmark measures elapsed times on artificial workloads. It does not establish CPU, token or production savings. Resource declarations and risk coverage still need review. Awaiting independent review.
