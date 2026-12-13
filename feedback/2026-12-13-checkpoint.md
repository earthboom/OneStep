# Resume verification when the verifier exits before publishing its result

- Date 2026-12-13
- OneStep version 31af9c94 with local SQLite recovery support
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Local Windows receiver, SQLite handler and recovery command

## Expected and observed

The original runner wrote a trusted result only after processing. A terminated verifier could leave committed business rows but no result for the existing recovery command. Starting a new run would create another delivery and lose the connection to the original attempt.

## Correction and verification

The [journal](../tools/checkpoint_evidence.py) publishes a blocked snapshot before each processor receives its input. A separately retained digest identifies the original evidence and outstanding PID. The [recovery command](../tools/recover_evidence.py) revalidates the delivery, reconciles the original SQLite ledger and resumes only outstanding work. The host checks its database base under the write lock. A late process cannot apply the original request after another process has recovered it. See [usage and limits](../agents/references/checking-evidence.md#resume-after-verifier-termination).

The [ZIP trials](../benchmarks/results/2026-12-13-checkpoint.json) and [chart](../benchmarks/results/2026-12-13-checkpoint.png) cover six conditions repeated three times per compiler. All 36 retained the execution identity and six distinct effects. Repeat requests left the database unchanged. A stop after the first commit required three remaining changes. Interrupted final publication, injected output errors and interruption after the repair commit required no additional writes. The [tests](../tools/test_checkpoint_evidence.py) also check invalid pins, altered state, a live verifier, a delayed orphan, a processor crash and restart from a persisted log.

K-CODE-PENDING-WRITE-ACKNOWLEDGEMENT and K-CODE-MATCH-RESULT-SETTLEMENT informed reload and retry decisions. K-CODE-DESIGN-VALIDATION-EVIDENCE and R-CODE-UE-EVIDENCE-PROXY informed fault placement, real readback and unchanged-state checks. The Git-specific interruption and engine details were not transferable. Unbound project sources were excluded.

## Limits

The first checkpoint follows verified reception and SQLite initialization. A trusted digest and retained local files are necessary. Actual process stops and injected output failure were tested. OS reboot, power loss and external services were not tested. Awaiting independent review.
