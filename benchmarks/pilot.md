# First matched benchmark • 2026-12-12

One serial run of five synthetic tasks per condition, using gpt-6-sol through Codex CLI 0.163.0, Windows and Python 3.12.16. The tested OneStep guidance digest begins 1e6468b3960a (local changes on 5ab3dac6). [Protocol](README.md) · [Locked criteria](rubric.json) · [Sanitized trial results](results/2026-12-12.json)

| Arm | Passed | Missed checks | Mean seconds | Mean uncached tokens | Total commands |
|---|---:|---:|---:|---:|---:|
| A · project alone | 4/5 | 3 | 38.32 | 2,497 | 26 |
| B · OneStep, empty stores | 4/5 | 1 | 57.03 | 14,492.8 | 57 |
| C · OneStep, prepared stores | 4/5 | 1 | 58.53 | 17,643.4 | 55 |

The time and token figures are means per task. Input excludes cached tokens in this table. Command totals cover completed shell events. Each arm has 17 requirements across five tasks. The pass count is strict. One missed requirement fails the task.

- **Review.** All found the duplicate-stop delay. A and C identified the reset but left the existing test's coverage gap implicit. B named the gap. A checked neither adjacent behavior, B checked a new fade after resuming, and C checked that and cancellation of a pending start. C opened the relevant problem and the incompatible legacy case before testing. This is evidence of a more complete check on one defect.
- **Fiction, planning and claim review.** All preserved the later reveal, distinguished the ideal reward rate from actual progression, and rejected a retention comparison across different populations and windows. The hourly 3,000→6,000 calculation and the per-minute 50→100 calculation received equal credit.
- **Spacing.** All returned the required sentence with zero shell commands.

An AI evaluator checked the public CLI results and answers against the frozen rubric with condition information available. Spacing used exact text comparison. Raw events, answers and hashes remain in the local ignored run directory. Three Git ownership warnings were recovered. One B planning command tried a missing guide and continued from supplied evidence. A shell exit code alone does not identify a failed lookup. No command was observed reading the evaluator or another answer.

The sample shows fewer missing checks with OneStep alongside higher time and token costs. Pass counts tied. No repeatability estimate is available. Cases share a host with user instructions and variable cache reuse. Only review includes an incident. The suite tests access to prepared lessons, not learning over time. A next trial should use an unseen defect, rotate order across repeats and check whether adjacent coverage improves without the same input cost.
