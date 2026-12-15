# Keep recovery history from obscuring changed and deferred checks

- Date 2026-12-14
- OneStep version 1d217a81 with local adaptive scheduling
- Scout, Revise, Code, Code Design and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

The [earlier comparison](../benchmarks/results/2026-12-14-adaptive.json) exposed a cost of promoting a recovered check. A new Alpha fault was delayed from 120.09 to 531.29 ms while Gamma moved forward. A changed test, a newly staged provider version and repeatedly deferred independent checks need a chance to move forward. Keep the selected scope, cost estimates, prerequisite gates and mandatory controls.

## Change and evidence

[Learning](../tools/verification_learning.py) limits recovery credit and tracks actual input changes across the dependency graph. [Scheduling](../tools/verification_schedule.py) records eligible checks that lost a worker slot while resources were available. One longest-deferred check per risk tier can receive a bonus after three deferrals. Eligibility comes from actual dispatch. Dependency waits, resource contention and reuse contribute no sample. The [guide](../agents/references/checking-evidence.md#explore-new-risks) explains the assumptions and the comparison mode. [Tests](../tools/test_verification_exploration.py) exercise repeated turns, reset, cold contracts, new code, digest binding, high-risk priority and excluded waits. The rotation fixture initially retained unrelated imports and discovery blocked it. Removing those imports from the temporary fixture allowed the isolated case to run with discovery intact.

K-CODE-CHANGE-TESTS guided the held-out faults. K-CODE-PERFORMANCE-All 36 outcomes matched. All 27 faulty runs caught the fault and blocked the descendant. Relative to history-only scheduling, median first detection for a new Alpha fault changed from 527.58 to 123.43 ms. For a different Gamma fault it changed from 108.82 to 114.56 ms. With both Beta and Gamma edited it changed from 118.47 to 514.57 ms because deferred Beta ran first. In each scenario trial and mutation counts agreed across strategies. The packaged guide, 112 packaged checks and 19 packaging tests passed. A benchmark rotation detected inconsistent guidance during a documentation edit. The full 66-test suite passed after freezing the inputs. A separate seeded check of 300 dependency graphs verified repeatability, policy bounds, resource exclusion, worker limits and prerequisites.MENT guided equal work and rotating conditions. R-CODE-UE-EVIDENCE-PROXY informed the passing original before injecting regressions. R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed actual descendant blocking. Graphics, external systems and engine builds were not relevant to this scheduler policy.

The [experiment](../benchmarks/test_adaptive.py) trained one pinned series, then froze it for 36 serial runs with four scenarios, three strategies and three rotations. The three independent Python checks had equal declared costs and shared one descendant. MEASURE See [data](../benchmarks/results/2026-12-14-exploration.json) and [chart](../benchmarks/results/2026-12-14-exploration.png).

## Limits

These bonuses are policy choices. Simultaneous changes can delay a real failure when another changed check receives priority. This controlled comparison cannot predict production latency or provide an upper bound on waiting. Independent review pending.
