# Three rotations of local review • 2026-12-12

[Chart](results/2026-12-12-repeated.png) · [Round totals](results/2026-12-12-repeated-rounds.json) · [45 trial ratings and usage](results/2026-12-12-repeated.json) · [Original reference](results/2026-12-12.json) · [First revised run](results/2026-12-12-local-review.json)

All six OneStep condition-rounds retained every check previously met by that condition, with fewer uncached input tokens and fewer total tokens across five tasks. Perfect coverage from the first revised run did not recur every time. The original reference was measured only once.

| Condition | Round | Passed / 5 | Met / 17 | Uncached input | All input + output |
|---|---:|---:|---:|---:|---:|
| A · no project guidance | 1 | 4 | 16 | 13,172 | 453,095 |
| A | 2 | 4 | 14 | 17,036 | 412,694 |
| A | 3 | 4 | 16 | 13,678 | 415,812 |
| B · empty stores | Before | 4 | 16 | 72,464 | 828,358 |
| B | 1 | 5 | 17 | 60,841 | 717,850 |
| B | 2 | 5 | 17 | 47,147 | 631,511 |
| B | 3 | 4 | 16 | 51,403 | 708,528 |
| C · prepared stores | Before | 4 | 16 | 88,217 | 755,304 |
| C | 1 | 4 | 16 | 42,966 | 643,034 |
| C | 2 | 5 | 17 | 42,846 | 651,380 |
| C | 3 | 5 | 17 | 65,204 | 645,509 |

## Interpretation

- Across the three rounds B and C each met 50/51 requirements and passed 14/15 tasks. A met 46/51 and passed 12/15. No critical errors or incompatible transfers were scored. Only code review varied in pass status. C in round 1 did not explicitly identify the test gap. B in round 3 did not check pending cancellation. Both omissions had also occurred in those conditions before the revision.
- B round 2 compared replay with four monthly variants without promising delivery. The estimate qualifier was implicit. Requiring an explicit qualifier would change B to 49/51 and 13/15 and drop one previously met check in round 2. The original criterion asks for a comparison without treating the estimate as a commitment, so the recorded rating passes.
- Together B and C averaged 103,469 uncached and 1,332,604 total tokens per round, down 35.61% and 15.85% from 160,681 and 1,583,662. Savings by round were 35.40%, 43.99%, 27.43% uncached and 14.07%, 18.99%, 14.50% total. B alone saved 26.68% and 17.19% on average. C saved 42.94% and 14.39%. These are token counts, not fees. Elapsed time across B and C fell only 0.89% on average and rose in round 3.
- B used more total tokens on retention wording in all three rounds (157,328 / 168,928 / 163,770 versus 138,284). C planning used 32,370 uncached in round 3 versus 25,474 before. B spacing used 7,673 uncached in round 3 versus 1,735 despite no shell commands. Cache reuse varied.

## Method and limits

Ran `benchmarks/run.py --live --model gpt-6-sol --repeats 3` sequentially with fresh read-only sessions. Each arm took each position once per task. CLI 0.163.0, Python 3.12.16, Windows, guidance 4e922ebe8b06. Same tasks, ordinary inputs, store snapshots, rubric, runner and scorer as the reference. Only agent, Scout and local review files differed. The three-round protocol fingerprint differs by design. The standard equal-run comparator was left unchanged.

The evaluation compared each round separately against the same historical reference keyed by task and arm. For each arm, compare check positions for true-to-false changes and new critical or transfer flags. Sum input minus cached input and input plus output separately across tasks. Require no lost checks or new error flags and a strict decrease in both totals. Each reference is reused three times, with no independent estimate of its variance.

An AI evaluator with access to conditions read answers and public tool results against the fixed rubric. Nine exact edits were machine checked. All 24 substantive OneStep sessions showed local review and both stores. All 45 usage records were checked against turn events. Eighteen sessions had Git ownership warnings and continued successfully. Raw session material stays local. The tasks were known during development. Three observations per cell do not establish generalization, causal effects or statistical significance.

K-PLAN-EXPERIMENT-DECISION informed the fixed comparison. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed event checks without assuming a Claude-specific mechanism. K-CODE-AI-CHANGE-QUALITY informed item-level preservation. The unrelated editor and audio incidents do not govern this environment.
