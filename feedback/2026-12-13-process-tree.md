# Verify every launch against its actual parent and its own DLL observations

- Date 2026-12-13
- OneStep version 31af9c94 with local direct-child execution checks
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows x64, reviewed MSVC and C# sources

## Expected and observed

The direct-child implementation rejected a count of two and keyed evidence by output path. It rejected grandchildren and repeated launches even when they were intended. Counting launches only by executable would also accept three grandchildren under one worker and one under another when two each are required.

## Correction and evidence

The [contract](../agents/references/checking-evidence.md#verify-repeated-and-nested-processes) declares nested children and a positive count per parent. The [build](../tools/binary_evidence.py) compiles each distinct output once. The [observer](../tools/child_trace.py) keeps handles through job completion, recording actual parent links and independent evidence for each PID. The [audit](../tools/check_evidence.py) walks from the verified root after collection. It checks per-parent counts, rejects unconnected records and verifies module signatures, hashes, process identity and exit per instance.

The [ZIP trials](../benchmarks/results/2026-12-13-process-tree.json) and [chart](../benchmarks/results/2026-12-13-process-tree.png) compare Framework and MSVC in fresh directories. Six conditions ran three times per compiler. Twelve concurrent or sequential launches of the full tree passed. Eighteen cases with a missing worker, 3+1 split or one omitted DLL call blocked. Six nonzero grandchild exits failed. All parents printed 42. Successful trials repeated the run and separately rejected stale leaf source, DLL source, EXE and DLL. The [regressions](../tools/test_child_evidence.py) include late parent observations, SDK entry assemblies, same-image recursion, wrong PID, orphaned branches, cyclic records and prerequisite gating.

K-CODE-CONCURRENCY-LIFETIMES and K-CODE-RESOURCE-OWNERSHIP informed lifetime through completion. K-CODE-API-CONTRACTS informed the default count and compatibility. K-CODE-UE-PIE-VERIFICATION and R-CODE-UE-EVIDENCE-PROXY informed consumer identity. K-CODE-CHANGE-TESTS informed the equal-output and equal-total controls. Engine mechanisms and unbound project sources were excluded.

## Limits

Counts are fixed per parent. This trusts the instrumentation and independently retained digest. Concurrency tests launch without waiting and do not assert simultaneous scheduling. Check arguments, per-request outputs and effects independently. Awaiting independent review.
