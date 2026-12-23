# Local software implementation

Use for local changes with a settled design. Use existing project tools.

1. **Establish the contract.** Check project instructions, relevant docs, callers, source, tests and relevant prior decisions. Trace the public entry point through affected files to outputs and errors. Identify environment and test commands. Resolve conflicting expectations before relying on them. Map each requirement and preserved behavior to an observable check. For changed intent retain unaffected obligations and replace obsolete expectations.
2. **Before editing**, establish the baseline. Reproduce defects and capture a failing regression where practical. For new behavior choose an independent example that would fail on the old version. Check the intended change against affected callers. If a design choice remains open, impact widens, or the contract cannot be settled locally, resolve the uncertainty before dependent work.
3. **Implement one coherent change.** Preserve unrelated edits, established interfaces and valid assertions. Keep a shared rule consistent across callers. Update affected tests and documentation. Justify any removed or weakened assertion against the changed contract.
4. **Verify and review the actual revision.** Build or prepare the affected target. Run discovered regressions and exercise the real public interface through its consumer. For stateful changes apply [code checks](../../vegabond-review/references/local-review.md#code-review-checks). Include both sides of changed decisions, values below, at and above applicable thresholds, and a case that distinguishes revisions. Compare results, state and absent effects with independent expectations. Inspect the diff, callers and tests for omissions. Fix at the cause, repeat affected checks and verify the integrated result.

Report actual checks and material gaps. Keep blocked checks open. Reuse valid evidence when continuing, rechecking changed requirements, dependencies and behavior.
