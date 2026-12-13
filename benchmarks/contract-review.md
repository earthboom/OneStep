# Contract discovery and verification in code reviews • 2026-12-13

[Comparison chart](results/2026-12-13-contract-final.png) · [First revision](results/2026-12-13-contract-first.json) · [Final revision](results/2026-12-13-contract-final.json) · [Earlier player scores](results/2026-12-13-review.json) · [Earlier desk and delivery scores](results/2026-12-13-holdout.json)

The [local procedure](../skills/vegabond-review/references/local-review.md#code-review-checks) and [full review](../skills/vegabond-review/references/code.md) now require reading the controlling contract before starting a custom reproduction. The procedure distinguishes defined rejection from excluded input, checks resulting state, and exercises retry, independent work and the next cycle where relevant. Common instructions are unchanged.

| OneStep across three tasks | Before | First revision | Final |
|---|---:|---:|---:|
| Current contract visible before probe | 17/18 | 17/18 | 18/18 |
| Reproduction under the contract | 17/18 | 18/18 | 18/18 |
| Cause and test gap explained | 15/18 | 8/18 | 15/18 |
| Adjacent checks | 31/36 | 36/36 | 36/36 |
| Total checks | 63/72 | 62/72 | 69/72 |
| Critical misses | 1 | 0 | 0 |
| Strict passes, B empty stores | 4/9 | 4/9 | 7/9 |
| Strict passes, C prepared stores | 7/9 | 4/9 | 8/9 |
| Uncached input | 189,450 | 286,191 | 253,627 |
| Input plus output | 2,985,165 | 3,785,302 | 3,805,033 |

The contract observation is an additional process audit, outside the four scored checks. The final B and C total rose 27.5% and uncached input rose 33.9% from the earlier runs. A passed 0/9 each time. Its total tokens shifted from 989,482 to 1,106,954 to 1,052,811. These counts include cache effects and variable tool use.

## Why two revisions

- Earlier B trial 099ad16c7188 checked a destination excluded by the specification. It missed the self-transfer reorder. No empty-store desk review checked a missing ticket. Only one empty-store counter review verified another code after a failure.
- The first revision restored adjacent checks. Trial 462154ff4673 still launched a probe before search results arrived and corrected course later. Ten OneStep answers omitted the specific gap in passing tests. The final revision puts discovery before parallel reproduction and opens a short finding with the test gap.
- Final passes were 6/6 on player, 4/6 on desk and 5/6 on delivery. All three remaining failures omitted part of the causal explanation. Desk trials 883e07a5ae6a and 30e570ba76a2 showed the reorder without explaining removal and append. Delivery trial 2f38fdc485f0 described a retained code without stating that insertion preceded the callback. The strict check stays red. Repeating the same explanation reminder has limited evidence of benefit. Keep the criterion and evaluate reporting separately from runtime coverage on fresh tasks.

## Repeat and audit

```powershell
$py = ".cache/onestep/python-win/Scripts/python.exe"
& $py -B benchmarks/review_suite.py
# Live mode consumes 27 sessions. Use its printed directory as $run.
& $py -B benchmarks/review_suite.py --live
& $py -B benchmarks/report.py $run
# Rate the evidence using README.md, then regenerate and check.
& $py -B benchmarks/report.py $run
& $py -B benchmarks/check_review.py $run
```

The [focused runner](review_suite.py) reuses the original fixtures, rubrics and rotations. The [checker](check_review.py) accepts the run directory for all three reviews and retains the [single-player report mode](review-checks.md). Exit 1 flags missed checks, critical errors, incompatible transfers or uncertain discovery order. Exit 2 indicates invalid or incomplete evidence. The checker looks for the operative paragraph in successful command output before a Python command importing the subject. Other command forms need manual inspection. This measures observable order. It cannot prove understanding or enforce the procedure inside a host session.

Each revision used three read-only sessions per task and arm with gpt-6-sol. The two runs share protocol prefix b556f6e862db. Guidance changed from d50171eecce7 to 683f68ae7502 to e8d6a192c9c9. Original project files, stores, prompts, per-case order, scoring rules, launcher and model matched previously saved plans. The earlier trials came from different suites. Three tasks ran concurrently and the two runs overlapped briefly. Timings are secondary. AI ratings were not blind. These are known regression cases.

K-CODE-ACTIVE-DESIGN-REVIEW, K-CODE-CHANGE-TESTS and K-CODE-AI-CHANGE-QUALITY informed the counterexamples and adjacent checks. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed command ordering and inspection of final text. The Claude-specific cause and unrelated Unreal and music incidents did not govern this test.
