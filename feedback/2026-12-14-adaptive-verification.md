# Learn verification order without treating failures as reusable passes

- Date 2026-12-14
- OneStep version 1d217a81 with local risk scheduling
- Scout, Revise, Code, Code Design and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

The scheduler retained passing timings only after the whole suite passed. A real provider regression that blocked a descendant supplied no future priority signal. Counting every unsuccessful trial would also reward intentionally killed mutants, infrastructure failures and repeated retries. Learn from observed recoveries while preserving the mandatory checks, previous evidence, waiting states and failure gate.

## Change and verification

[History](../tools/verification_learning.py) is explicitly pinned separately from successful evidence. It keeps a bounded recent window per compatible test contract. Original mismatches or assertions become candidates. Passing the same test after staged code changes can promote the candidate. A different oracle or requirement contract starts fresh. The policy weight can increase but cannot fall below its original value. The [runner](../tools/selective_recheck.py) can save history after a stable failure without writing a pass file. Reuse adds no samples. See the [guide](../agents/references/checking-evidence.md#learn-from-prior-checks) and [CLI tests](../tools/test_verification_learning.py).

K-CODE-CHANGE-TESTS guided independent boundary input checks and preserving the oracle. R-CODE-UE-EVIDENCE-PROXY guided checking original trials and excluding injected failures. R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed blocking consumers after a failed prerequisite. K-CODE-PERFORMANCE-MEASUREMENT guided alternating the modes with the same workload. No GPU, engine or external system claims apply.

The [benchmark](../benchmarks/test_adaptive.py) trains on one successful suite, a changed upper boundary in Gamma and a restored provider. It freezes the history and compares static and learned serial plans with equal declared costs. Three repetitions each cover a passing suite, a different boundary fault in Gamma and a new Alpha fault. All 18 verdicts matched expectations. All 12 faulty runs detected the fault and blocked the descendant. Median dispatch-to-detection time for Gamma fell from 923.47 to 106.06 ms. For Alpha it rose from 120.09 to 531.29 ms. Median successful dispatch duration rose from 1269.40 to 1287.67 ms. The packaged guide and 106 related tests passed. The benchmark and distribution suites passed 66 and 19 tests respectively. See [raw data](../benchmarks/results/2026-12-14-adaptive.json) and [chart](../benchmarks/results/2026-12-14-adaptive.png).

## Limits

A recovery cannot establish defect causation. Timing and order effects are workload-specific. The recent observations of a selected local test are not a population failure rate. Independent review pending.
