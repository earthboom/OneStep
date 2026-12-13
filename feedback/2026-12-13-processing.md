# Verify business processing after receipt

- Date 2026-12-13
- OneStep version 31af9c94 with local Windows receiver support
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Local Windows task delivery with isolated SQLite business data

## Expected and observed

A delivery acknowledgment proves storage at the receiver. In a controlled AI check the receiver-only audit passed after a downstream account update was rolled back and the balance stayed at 10. That result was valid for delivery, but insufficient for a claim that processing finished.

## Correction and verification

The [guide](../agents/references/checking-evidence.md#verify-processing-after-delivery) describes an optional per-task business contract. The [host](../tools/process_delivery.py) runs the reviewed handler inside a transaction and records changes in the same commit. The [checker](../tools/processing_evidence.py) binds execution, receiver, actual handler PID and receipt, then compares durable changes and the reopened database with independent expected values. A Windows virtual environment initially launched a separate interpreter PID. Starting and fingerprinting the base interpreter directly preserved the PID check.

In [packaged trials](../benchmarks/results/2026-12-13-processing.json) all 36 hosts printed OK and delivered 63 and 88. The [chart](../benchmarks/results/2026-12-13-processing.png) covers three fresh builds per condition and compiler. Six runs completed. Twenty-four rollback, partial, redundant-write or lost-response cases failed. Six modifications after initial success blocked re-audit. Removing one processing receipt also changed dependent readiness from true to false. [Tests](../tools/test_processing_evidence.py) cover stale code, invalid prerequisites, missing storage and mixed records.

K-CODE-MATCH-RESULT-SETTLEMENT informed the partial write, rollback and lost acknowledgement cases. K-CODE-DESIGN-VALIDATION-EVIDENCE and R-CODE-UE-EVIDENCE-PROXY informed independent readback and mutation after a passing baseline. Game-specific mechanics and unbound sources were excluded.

## Limits

Per-task SQLite transactions on a fresh local test database. A committed failed attempt can leave durable changes. No automatic replay, production service verification or batch-wide rollback. Awaiting independent review.
