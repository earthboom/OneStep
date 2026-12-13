# Cumulative input on 2026-12-13

[Final](results/2026-12-13-grouped-reads.json) OneStep input fell **17.0%** against the [baseline](results/2026-12-13-local-reads.json). All 72 original checks and all 18 contract-order checks passed. All three required guides appeared once per review with no extra full guides. There were no critical errors or incompatible transfers in B or C.

![Cumulative input](results/2026-12-13-grouped-reads.png)

| Arm | Command groups | Total input | Uncached input | Passed reviews |
|---|---:|---:|---:|---:|
| A | 39 → 42 | 1,058,649 → 1,160,044 | 31,961 → 42,348 | 0 → 0 |
| B | 54 → 41 | 1,601,172 → 1,348,810 | 91,540 → 77,130 | 9 → 9 |
| C | 54 → 40 | 1,654,835 → 1,353,222 | 101,811 → 113,030 | 9 → 9 |
| B + C | 108 → 81 | 3,256,007 → 2,702,032 | 193,351 → 190,160 | 18 → 18 |

Across B and C, input fell in all three rounds (1,035,382 → 942,637, 1,063,618 → 915,340 and 1,157,007 → 844,055). All 13 reviews with fewer groups used less input. Five with unchanged group count used 15,673 more input tokens in aggregate. Commands rose from 155 to 185, while cached input fell from 3,062,656 to 2,511,872. Output rose from 41,699 to 49,780. Input plus output fell from 3,297,706 to 2,751,812. **The joint savings gate failed** because C used 11.0% more uncached input. The improvement applies to cumulative input in these trials.

## What changed

When the [duplicate reads](local-reads.md) were removed, B and C used fewer commands (239 → 155) and printed fewer characters (822,497 → 443,866). Yet total input rose from 3,044,248 to 3,256,007. The 211,759 increase consists of 280,448 more cached tokens and 68,689 fewer uncached tokens. The output decrease of 904 is separate.

A command group begins when a command starts with no other command active. Overlapping commands count together. Groups rose from 96 to 108. In the nine matched reviews with more groups, input increased in all nine, by 291,022 combined. In three with fewer groups, input fell by 102,859. Six unchanged counts contributed another 23,596. In one recorded example the two entry guides, local guide, inventory, sources and store lookup ran sequentially. Some sessions then repeated an inventory or file read. This supports the hypothesis that extra trips through a growing context were expensive. CLI logs expose aggregate usage, without per-request token counts. The no-guidance control also moved. These observations cannot isolate cache policy or attribute exact tokens to a command.

The [entry instructions](../AGENTS.md) now pair initial guidance with bounded discovery. [Scout](../skills/vegabond-scout/SKILL.md) groups relevant source reads with the local guide. [Local review](../skills/vegabond-review/references/local-review.md) keeps searches separate from contract reads and pairs independent tests with the custom probe only after inspecting requirements. Gaps and dependencies still require follow-up.

## Reproduction and limits

Each run has 27 new read-only Windows sessions with gpt-6-sol. There are three known tasks and three rotations of A (no guidance), B (empty stores) and C (synthetic references). Only AGENTS.md, Scout and local review changed relative to the immediately preceding baseline. Prompts, ordinary inputs, stores, scorer and declared environment matched. Ratings use the original four checks per review and separate critical and transfer checks. The sequence check requires the operative paragraph in a successful command before any custom probe.

Run the [suite](review_suite.py) and follow the [rating procedure](README.md#rate-and-report). Use the two scored directories with the [profiler](input_profile.py). It matches trials by case, repeat and arm and verifies report usage against the event evidence. The published [aggregate profile](results/2026-12-13-input-profile.json) omits raw transcripts.

```powershell
python benchmarks/input_profile.py $before $after
python benchmarks/check_review.py $after
python benchmarks/check_local_reads.py $after
python benchmarks/check_savings.py benchmarks/results/2026-12-13-local-reads.json benchmarks/results/2026-12-13-grouped-reads.json
```

K-CODE-PERFORMANCE-MEASUREMENT and K-CODE-AI-CHANGE-QUALITY motivated the matched end-to-end comparison. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER motivated using events and actual outputs. The historical host explanation and unrelated engine records were excluded. Manual scoring, known cases, concurrent sessions and variable caching limit generalization. These counts measure neither fees nor isolated model calls.

## Intermediate and boundary checks

The [first attempt](results/2026-12-13-grouped-pilot.json) reduced groups to 77 and total input to 2,545,795. The 17 reviews with fewer groups all used less input. All 72 rubric checks passed. In receipt B2 the contract printed before the probe, but a trailing search had no matches and the whole command exited 1. The order gate therefore confirmed only 17 of 18 reviews. Keep this run separate. The final instructions separate exit statuses, with no changes to the gate.

Three separate checks outside the review totals used identical prompts and ordinary inputs to the earlier examples. The exact spacing answer required no commands (21,757 → 21,796 input). The submitted function passed one-shot iteration, order, duplication, zero and negative tests. A separate check compared ordered pairs at five limits (178,536 → 135,445 input). The service design review read design criteria, reproduced two reservations on retry after a lost response, verified a second order and withheld release (243,219 → 207,763 input). Each ran once per version.
