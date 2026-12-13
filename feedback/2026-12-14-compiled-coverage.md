# Link changed C++ and C# lines to observed execution

- Date 2026-12-14
- OneStep version 1bb016f6 with local execution coverage changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows MSVC, .NET Framework and .NET SDK 11, Visual Studio coverage console

## Expected and observed

A verified executable could produce the expected output while skipping a changed function or branch. All 12 incomplete runs passed the previous full audit by default. Requiring measured coverage blocked even a real hit because compiled lines had no measurement.

## Correction and evidence

[Compiled coverage](../tools/compiled_coverage.py) wraps the existing process verifier in a single collection session. The runner matches the module name, debug identifier and staged source path, compares the SHA-256 source checksum when supplied and records the symbol and report digests. The SDK uses portable PDB identifiers and temporary source names. Each receipt binds the observations to the current inputs, run and verified images. Missing or partial lines and unmapped candidates keep completion open. See the [guide](../agents/references/checking-evidence.md#verify-changed-compiled-lines).

The [benchmark](../benchmarks/test_compiled_coverage.py) ran four cases per compiler three times in fresh Git repositories, comparing the earlier working source with the rebuilt ZIP. [Data](../benchmarks/results/2026-12-14-compiled-coverage.json) and [chart](../benchmarks/results/2026-12-14-compiled-coverage.png) show all 24 decisions matched after the change. It blocked all 12 cases of skipped code and six wrong outputs, and accepted six correct executions.

All ten [additional tests](../tools/test_compiled_execution.py) passed against the extracted tools. These include DLLs, SDK host and library, child execution, a partially covered conditional, reuse, stale symbols, swapped receipts and mismatched paths. An additional MSVC header trial allowed a dependent check after a hit and blocked it after a miss with the correct output.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed tests through the stable CLI, baseline comparisons and independent output checks. R-CODE-UE-EVIDENCE-PROXY informed testing a positive control and a distinguishing failure. R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR informed checking file lifetime during a reused build. Unreal-specific procedures, external stores and generic maintainability metrics were outside this execution claim.

## Limits

This is line coverage for the collected process tree, aggregated by image. It cannot distinguish repeated instances of the same image at line level. Unsupported compilers, other platforms, deleted code and release configurations need separate checks. The trusted collector and project may affect timing. Complex source constructs can yield unmapped or ambiguous lines. Awaiting independent review.
