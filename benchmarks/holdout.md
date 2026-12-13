# Ten new tasks • 2026-12-13

[Chart](results/2026-12-13-holdout.png) · [90 ratings, evidence notes and usage](results/2026-12-13-holdout.json) · [Cases and frozen checks](holdout.json) · [Runner](holdout.py)

C passed seven more trials than A, using 84.6% more total tokens and 4.95 times the uncached input. Against B it gained four passes for 6.1% more total tokens. B outscored A by three passes with 73.9% more total tokens. No incorrect transfer was scored. Totals include cached inputs and output. They do not establish fees.

| Condition | Passes by round / 10 | Passed | Checks | Critical | Uncached input | Total tokens |
|---|---:|---:|---:|---:|---:|---:|
| A | 5 / 5 / 6 | 16/30 | 93/120 | 2 | 84,914 | 2,868,988 |
| B | 7 / 6 / 6 | 19/30 | 107/120 | 1 | 393,469 | 4,990,536 |
| C | 8 / 8 / 7 | 23/30 | 112/120 | 0 | 420,658 | 5,296,677 |

## Where the difference came from

- **Code reviews** accounted for four of C's seven gains over A. A passed 0/6, B 1/6 and C 4/6. On self-transfer, A reproduced the reorder once, B twice and C three times. All three critical misses tested a nonexistent destination outside the contract. B round 3 (099ad16c7188) read the review guide but skipped current.md. B never checked a missing ticket. C always checked it. C round 3 showed the reorder but omitted removal and append from its explanation.
- On failed delivery, all A trials reproduced a blocked retry using RuntimeError. The contract and first check specifically require ValueError. B checked a distinct successful code only once. C round 2 named the existing duplicate test but left its missed failure path implicit. Accepting that as an explanation would give C one more pass. The original rating stands.
- **Game planning** contributed the other three gains. In the kiln case all nine decisions were correct. Two A answers lacked a complete order and turn demonstration. On relay, all nine rejected the excessive score, but only C round 2 supplied both round traces, the original excess and a player switching measure. Enumerating scores alone does not measure behavior.
- **Code implementation, fiction and sync** tied at 15/15 per condition. Their checks did not distinguish the conditions. Try a cheaper route on these tasks only after verifying preservation on new, harder cases.
- **Completion rates** scored 0/9 strict passes despite nine sound decisions. The high-rate group's share grew from 10/110 to 100/110. All answers omitted this explicit composition shift. Equal-weight completion stayed at 65% and north fell from 90% to 80%. The compound criterion required both the pooled calculation and mix explanation. In future tests ask for the explanation explicitly or separate it from decision accuracy.

**Priority.** Test whether locating the current contract before probing and reconciling rejected-input checks with the evidence reduces critical misses without relying on case hints. Keep the previous [player recheck](review-checks.md) for regression. The harness guidance was unchanged during this evaluation.

## Method and limits

These tasks were new to this evaluation. The author saw the cases and fixed the scoring rules before the first model call. Each actor was directed to use only its synthetic project under the [existing run protocol](README.md). The local plan was frozen before execution (SHA-256 `70b2df0f637f4602d21ed21f74f6c6ebbe15a00279da16eddaaffdf99d2565a8`). Protocol `7a0e9320827e`, guidance `d50171eecce7`, Codex CLI 0.163.0, gpt-6-sol. The earlier player review used the same guidance. Results from different tasks cannot establish a before/after change.

Each case ran three times per condition with rotating order. Three lanes worked on distinct cases concurrently, with serial sessions within each case. Host load, cache reuse and lane lengths affect timing. Each session was ephemeral and read-only. A had ordinary files including current and old rules. B added OneStep and empty indexes. C added one relevant hint and an out-of-scope historical record per case. These targeted hints can help directly. No claim of learning or general effectiveness follows from this sample.

The evaluator reviewed tool events and final answers by ID. The conditions could be inferred. Each pass needs four checks and neither error flag. Calculations and behavior checks may use visible traces. A requested explanation needs explicit reasoning. Acknowledging a passing test alone earns no test-gap credit. For implementation, the model submitted a function and ran it in memory. No repository integration or independent hidden test suite was measured. Fiction scoring covers specified narrative constraints only. Scores were assigned by AI. Repeating ten prompts measures variation within these cases.

Use this set for regression once published. Use fresh cases to evaluate future generalization. Retain the original suite separately. Lower token use only supports optimization when the relevant checks survive. Investigate a critical error before extending the affected procedure.

## Reproduce

```powershell
$py = ".cache/onestep/python-win/Scripts/python.exe"
& $py -B -m unittest discover -s benchmarks
& $py -B benchmarks/holdout.py
# Separate live command. This uses quota for 90 sessions.
& $py -B benchmarks/holdout.py --live
# Set $run to the printed live directory. Rate using README.md and the frozen plan.
& $py -B benchmarks/report.py $run
# Fill ratings.json, then regenerate and check.
& $py -B benchmarks/report.py $run
& $py -B benchmarks/check_holdout.py $run
python -B benchmarks/holdout_chart.py "$run/report.json"
```

The offline command only prepares the matrix. A CLI failure stops new sessions. The [validator](check_holdout.py) rechecks local evidence, ratings, fingerprints and aggregates. The local freeze detects drift, without cryptographic attestation of the evaluator. [Rendering](holdout_chart.py) requires Pillow and Noto Sans KR. Raw events remain local.

K-PLAN-EXPERIMENT-DECISION informed the fixed comparison and budget. K-CODE-CHANGE-TESTS informed the observable boundary checks. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed transcript review, without assuming a Claude-specific cause. K-GAME-ECONOMY and K-GAME-RESEARCH-USE informed storage and timing assumptions. K-FIC-RESEARCH-PLAUSIBILITY informed viewpoint, motive and cost checks. Unreal runtime incidents did not match these synthetic tasks.
