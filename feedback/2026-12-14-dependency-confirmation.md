# Confirm discovered dependencies with repeated live provider changes

- Date 2026-12-14
- OneStep version 18577d19 with local static discovery
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12 with MSVC and .NET Framework

## Observation and expectation

Static discovery reported the same Python dependency for an unused import, an ignored return and an asserted boundary. It could not tell which changed the test outcome. A current original, a repeated isolated change and a restored control should separate these cases before promoting an edge.

## Change and verification

Run [discovery](../tools/requirement_impact.py) with [the example](../benchmarks/examples/confirmation/review.json) and --discover. Review the dependency ID and command before adding --confirm with that ID. The [live verifier](../tools/dependency_confirmation.py) uses existing mutation trials and image receipts plus [Python call path evidence](../tools/dependency_probe.py). The accepted graph and observations can be saved without changing the manifest. Stale IDs, mixed paths, program errors and surviving mutants cannot confirm a dependency.

The [benchmark](../benchmarks/test_confirmation.py) ran ten conditions three times on each ZIP. The updated tool confirmed 12 positive cases and withheld all 18 negative cases. See the [results](../benchmarks/results/2026-12-14-confirmation.json) and [chart](../benchmarks/results/2026-12-14-confirmation.png). The packaged [guide](../agents/references/checking-evidence.md#confirm-a-dependency-with-live-execution) replay and 77 packaged requirement tests passed.

K-CODE-DEPENDENCY-DIRECTION informed the direction check. K-CODE-CHANGE-TESTS and R-CODE-UE-EVIDENCE-PROXY informed the unused and ignored controls. R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed the failed baseline stop. External account linking and Git branch recovery did not apply.

## Limits

Use trusted standalone checks only. Temporary copies cannot isolate external effects. Python checks specific file chains. Compiled cases establish effects in a two-source program. A positive case does not certify policy intent or the full test suite. Awaiting independent review.
