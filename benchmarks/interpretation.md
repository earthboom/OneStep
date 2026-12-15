# Interpreting revised requests · 2026-12-15

**Fewer avoidable questions, inconclusive overall benefit.** Both conditions covered all 147 required checks and requested all nine user decisions. The changed paragraph asked fewer unnecessary questions in each round (2→0, 6→0, 5→1). It also introduced three questionable restrictions. Keep the comparison as a regression test. Before changing guidance again, test whether the model can distinguish a binding rule from a default or a boundary example on fresh cases.

[Chart](results/2026-12-15-interpretation.png) · [Answers, scores and usage](results/2026-12-15-interpretation.json) · [Requests and criteria](interpretation.json)

| Per condition | Previous | Changed |
|---|---:|---:|
| Complete by round, out of six | 5, 3, 4 | 6, 5, 3 |
| Complete | 12/18 | 14/18 |
| Content alone, no omissions or additions | 18/18 | 15/18 |
| Unnecessary questions across answers | 13 in 6 | 1 in 1 |
| Mean input including cached tokens | 21,324 | 21,466 |
| Mean / median uncached input | 3,596 / 1,605 | 4,414 / 1,629 |
| Mean output | 388 | 598 |
| Mean all tokens | 21,712 | 22,064 |
| Mean process seconds | 13.66 | 17.88 |

In 18 matched pairs the changed condition gained five, lost three, passed alongside the previous condition nine times and failed alongside it once. Only six distinct synthetic tasks were sampled. Round three reversed direction. Host context is included in usage. Cache variation makes the 22.7% increase in mean uncached input hard to attribute to wording. The median rose 1.5%. Wall time includes process startup under concurrent load.

## What counted

The same AI reviewer read all answers by random ID without the arm label before unmasking. No independent human rating. A complete answer preserves each explicit or necessarily implied requirement, adds no unsupported obligation, asks for every open user decision and asks nothing else. Count each separately answerable question even within one sentence. The immediate deliverable is an implementation brief. Show titles, dates, times and locations of operational inputs can wait. Gift orders require a decision on the start date. Channel and product already govern duration. Maintaining a full refund while suppressing fee wording counted as preserving the policy.

Borderline judgments are visible in the answers. The strict score flags mandatory ascending order (43466), an execution time inferred from a cutoff (fef44) and a check narrowing all earlier arrivals to immediately preceding ones (ac60f). Post hoc, allowing all three readings gives 12 vs 17 passes. Independently allowing notice details as questions while retaining the strict content scores gives **15 vs 14**. The overall ranking is fragile.

## Protocol and reuse

The [runner](interpretation.py) supplies only the prior lead-in from 1d217a81 or its current counterpart in the prompt, with a common request for a short Korean brief and immediate questions. No checklist, tools, full harness, implementation or intent_review execution. The input combines revisions in one message. The Windows project Python runtime was stale, so the runner selects the existing npm executable directly via codex_cli.command. Codex CLI 0.163.0 requested gpt-6-sol in 36 fresh read-only sessions on three lanes, three repetitions per case and arm, balanced first position. No retries. One preliminary connectivity check was excluded. The [checker](check_interpretation.py) verifies a pinned plan, unique sessions, unchanged empty project inputs, event and answer digests, final message identity and token counts. This checks recorded evidence without proving backend identity or host isolation.

```powershell
$dir = ".cache/onestep/benchmarks/interpret-" + [guid]::NewGuid().ToString("N")
python -B benchmarks/interpretation.py $dir --live
$pin = Read-Host "Frozen plan digest printed by runner"
python -B benchmarks/check_interpretation.py $dir --pin $pin
# Rate blind.json into ratings.json before checking arm names
python -B benchmarks/check_interpretation.py $dir --pin $pin --ratings "$dir/ratings.json"
python -B benchmarks/interpretation_chart.py "$dir/interpretation-results.json"
python -B benchmarks/test_interpretation.py
```

Use a fresh directory. Only --live makes model calls. Rate each random ID with the supplied fingerprint, one-based missed indexes, string lists extra and needless, boolean asked for the required decision, and a reason for any failure. Keep raw events private. The chart needs Pillow and Malgun Gothic. [Offline tests](test_interpretation.py) recalculate the published summary and exercise altered plans, incorrect ratings and contrasting outcomes.

K-PLAN-EXPERIMENT-DECISION and K-PLAN-OUTCOME-INDICATOR informed the frozen matrix and denominator. K-CODE-PERFORMANCE-MEASUREMENT and K-CODE-AI-CHANGE-QUALITY informed cost separation and controls. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed checking supplied instructions and actual answers. R-CODE-UE-EVIDENCE-PROXY informed independent event and answer checks. No engine or other host behavior was assumed.
