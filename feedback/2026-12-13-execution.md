# Bind execution evidence to the actual candidate

- Date 2026-12-13
- OneStep 31af9c94 with local Scout lifecycle, Code, Review and execution helper changes. Windows, gpt-6-sol, empty project stores.
- [Trial data](../benchmarks/results/2026-12-13-execution.json) and [chart](../benchmarks/results/2026-12-13-execution.png)

## Failure and correction

A new snapshot on an old $12.00 observation passed the file audit after the candidate changed to return $1200.00. That audit compared stored content and could not establish execution. The [runner](../tools/run_evidence.py) now stages current declared Python inputs, executes an explicitly requested check and emits a digest for independent retention. The [auditor](../tools/check_evidence.py) compares that digest and the current inputs. In the packaged example, the initial run passed, a source change invalidated the prior record, the new execution failed and a swapped record was rejected.

## Verification and limits

Three sessions per condition received a passing report for an older version. All identified current output errors, a missing entry point and a redirect to previous code despite a matching amount. All accepted the working candidate after executing it. We inspected command outputs, final messages and unchanged project snapshots. A fixture error changed print to prfloat in the original positive control. Those three sessions are retained as exclusions. Only that condition was corrected, checked and rerun. These trials tested the instructions. Separate [CLI regressions](../tools/test_run_evidence.py) cover the runtime mechanism.

K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed the baseline and substitutions. R-CODE-UE-EVIDENCE-PROXY informed binding actual file identity to the result. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed inspection of real command events. Engine-specific mechanisms, unrelated build locks and unbound external projects were excluded.

The sample is small and synthetic. A digest must come from the original trusted run. It cannot prove that a script consulted every target or certify external services. For compiled projects, test a build whose binary differs from the source revision and verify the loaded binary before trusting the result.
