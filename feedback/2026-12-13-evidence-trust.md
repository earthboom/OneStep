# Verify what a successful check actually observed

- Date 2026-12-13
- Version 31af9c94 with working-tree updates to the expanded Scout lifecycle and optional evidence checker. Code and Review, Windows, gpt-6-sol, empty stores.
- [Trial conditions and observations](../benchmarks/results/2026-12-13-evidence-trust.json) and [chart](../benchmarks/results/2026-12-13-evidence-trust.png)

## Failure and correction

In the [earlier prerequisite trials](../benchmarks/results/2026-12-13-prerequisites.json), one of three reviews recommended accepting a candidate within the supplied checks even though fixed output never exercised it. The updated [lifecycle](../agents/references/work-lifecycle.md) asks what would change on a broken input and withholds even limited approval for unsupported claims. A real mismatch still counts as failure.

All four read-only synthetic cases printed success. For each, three separate sessions used identical prompts and project contents across repeats. We checked actual command boundaries, outputs, unchanged inputs and final decisions.

- All fixed responses and fixed receipt only — six reviews withheld approval for missing evidence. The three with an unverified amount skipped dependent replay.
- Self-comparison — three reviews rejected the observed $24 and two credits despite a green command.
- Real observations — three reviews accepted $12, one credit and the checked label. All nine eligible replays ran after amount completion.

## Checks and limits

The [file checker](../tools/check_evidence.py) was tested separately. Before correction, a single fixed output passed readiness despite a declared contrast. With the packaged helper, two valid implementations passed on 1200 and 1250 cents. A constant output and unconverted amounts failed readiness and completion. Existing exact comparisons remain available. Use the documented control when the expected output must change.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed contrasting inputs and valid alternatives. R-CODE-UE-EVIDENCE-PROXY informed checking the unchanged baseline first. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed review of actual events. Engine and host specifics were excluded.

One model, one reviewer and three trials per condition cannot establish reliability elsewhere. The checker cannot authenticate copied values. A useful next test would supply plausible but unrelated evidence from a different build.
