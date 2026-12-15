# Reuse verified local checks without losing affected consumers

- Date 2026-12-14
- OneStep version 18577d19 with local live dependency confirmation
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12 and .NET Framework

## Observation and expectation

The original confirmation snapshot captured the graph and trials but did not establish which independent tests could safely be skipped on a later revision. The same unchanged Python edge required four program invocations. A modified adapter must invalidate both the consumer and downstream checks while leaving unrelated tests eligible for reuse. A supplier regression must block dependent checks even if their prior results passed.

## Change and verification

The [runner](../tools/selective_recheck.py) rescans first, binds the selected plan to the revision and checks the stored digest against a separate pin. It compares previous and current dependency paths, replays changed edges and preserves matching receipts. Missing ownership or changed execution context expands verification. An unresolved scope or wrong pin stops it. [Usage](../agents/references/checking-evidence.md#selectively-recheck-verified-dependencies) describes the local contract. Initial standalone PowerShell trials produced different plan IDs. Only CODEX_TOOL_CALL_ID differed. Excluding this volatile metadata restored repeatability across sessions. [Tests](../tools/test_selective_recheck.py) distinguish an actual environment change and simulate evidence tampering, source changes during execution, deleted dependencies, failed prerequisites and unnecessary C# builds.

The [paired benchmark](../benchmarks/test_selective.py) used one extracted ZIP, a pinned first run and seven synthetic changes repeated three times each, alternating mode order. All 21 comparisons agreed on pass, failure and blocked descendants. The boundary defect was detected on every replay. Totals fell from 198 to 78 trials, 84 to 24 verified builds, 27.29 to 13.69 seconds, and 8,805 to 7,309 CLI stdout tokens. Timings include planning and process startup and exclude the first capture. The token count uses tiktoken 0.14.0 with o200k_base on the two responses separately. It excludes model reasoning and billing. See [data](../benchmarks/results/2026-12-14-selective.json) and [chart](../benchmarks/results/2026-12-14-selective.png). The packaged guide and 89 packaged tests passed.

K-CODE-DEPENDENCY-DIRECTION informed old and new consumer paths. K-CODE-CHANGE-TESTS and R-CODE-UE-EVIDENCE-PROXY informed the independent regression and full comparison. R-CODE-CHAINED-CHECK-DOES-NOT-GATE informed the failure stop. K-CODE-PRINCIPLE-REUSE informed using the existing runner. Graphics caches and unrelated account and Git incidents were inapplicable.

## Limits

Opt in only for deterministic authorized local checks with fully identified inputs. Review external dependencies and control the supplied context revision. Specialized checks remain separate. Awaiting independent review.
