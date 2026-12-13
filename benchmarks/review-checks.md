# Reviewing a defect missed by passing tests • 2026-12-13

[Before](results/2026-12-12-repeated.json) · [After](results/2026-12-13-review.json) · [Comparison chart](results/2026-12-13-review.png) · [Scoring procedure](README.md)

All six OneStep reviews met the four checks with no critical error or incompatible transfer. The empty-store B run in round 3 observed cancellation before scheduling again (item 21). The C answer in round 1 explicitly named the missing second stop. Some answers left preservation checks in command output only, which the rubric allows.

| Arm | Passed / 3 | Checks / 12 | Uncached input | Input + output |
|---|---:|---:|---:|---:|
| A | 0 → 0 | 7 → 7 | 13,293 → 12,064 | 452,012 → 329,777 |
| B | 2 → 3 | 11 → 12 | 40,706 → 31,035 | 589,358 → 525,729 |
| C | 2 → 3 | 11 → 12 | 33,686 → 36,809 | 531,840 → 506,349 |

A used project files alone. C included both relevant and incompatible history. Across B and C uncached input fell 8.8% and total tokens fell 7.9%. C alone used 9.3% more uncached input. A also used fewer total tokens. These are descriptive counts for the player case.

## What changed

Both earlier misses followed a read of the review guide. B in round 3 never scheduled work before trying to cancel it. C in round 1 reproduced the failure and reported a passing test without explaining what it missed. The [shared procedure](../skills/vegabond-review/references/local-review.md#code-review-checks) now pairs affected promises with observations, makes violations visible before later actions overwrite evidence, and checks for gaps before the answer. [Full reviews](../skills/vegabond-review/references/code.md) use the same section. The common agent instructions are unchanged.

K-CODE-CHANGE-TESTS informed the public-state probes. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed inspection of actual command output and final answers. The earlier incident concerned Claude, so we reused the audit method without assuming a common cause. K-CODE-AI-CHANGE-QUALITY informed the historical failure and invalid-input tests.

## Repeat the check

```powershell
$py = ".cache/onestep/python-win/Scripts/python.exe"
& $py -B benchmarks/run.py --live --model gpt-6-sol --case review --repeats 3
# Use the printed directory as $run. Generate and complete ratings as in README.md.
& $py -B benchmarks/report.py $run
& $py -B benchmarks/check_review.py "$run/report.json"
```

The [check](check_review.py) consumes completed ratings under the [current rubric](rubric.json). It requires three complete rounds by default. Set `--repeats` to the planned count. A must be scored and can fail. Exit 0 requires every B and C review to meet all four checks without a critical error or incorrect transfer. Exit 1 lists each missed requirement or error. Exit 2 indicates invalid or incomplete input. The historical report returns 1 for B #3 check 3 and C #1 check 2. Check rubric compatibility before reuse. The report only contains judgments and a combined protocol hash. The tool cannot establish their accuracy or enforce a review procedure inside a chat.

## Scope

The earlier run covered five tasks. We compared only its nine player rows with nine fresh read-only sessions, separate from whole-suite comparisons. Filtering the saved plan to review yielded the same protocol hash prefix `51bb54a9495a`. Prompts, ordinary files, stores, order within review, model, launcher, runner, recorded environment and scorer matched. Only the two review references changed in B/C inputs (`4e922ebe8b06` → `d50171eecce7`). An AI evaluator could see the conditions. Other local checks overlapped execution, sessions may share cache, and the intervening tasks differed. A small sample of one known defect cannot establish causality or general reliability.

## Separate transfer probe

One additional empty-store run per revision used a new cart with a single passing valid-batch test. The contract requires rejection of any nonpositive ID without modifying the cart and allows a later batch on the same cart. The implementation appends each valid ID before checking the next. Before execution we selected late rejection, cause and coverage gap, prior contents and the next successful batch as observations.

- Before, items 16 and 18 showed `(7,)` → reject `[4, 0, 3]` → `(7, 4)` → add `[9]` → `(7, 4, 9)`.
- After, items 17 and 21 showed `(4,)` → reject `[5, 0, 6]` → `(4, 5)` → add `[7]` → `(4, 5, 7)`. Item 16 failed with a quoting error and provided no runtime evidence.

Both answers explained the premature append and identified the normal-only test. Both traced the leaked item through the next batch. This supports preservation on one other example. The probe is excluded from player totals.
