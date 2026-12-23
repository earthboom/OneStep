# OneStep guidance comparison

Four tasks each ran once per condition using gpt-6-sol in Codex CLI 0.163.0. Each call had a fresh Git root, read-only policy and inline material. Tools were disallowed and no commands ran inside the trials. The first condition rotated across tasks. [Responses, checks, prompt digests and usage](results/reform.json) · [Runner and predeclared criteria](reform.py)

| Condition | Checks | Ready answers | Input | Uncached input | Output | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · task only | 14/16 | 3/4 | 86,214 | 11,974 | 1,266 | 56.810 |
| B · compact Agent | 14/16 | 3/4 | 87,312 | 13,072 | 1,249 | 54.734 |
| C · compact entry and selected material | 16/16 | 4/4 | 90,385 | 22,289 | 837 | 48.832 |
| D · pre-change entry and matched material | 16/16 | 4/4 | 102,422 | 28,182 | 1,533 | 58.064 |

Totals include host context. Uncached input subtracts only cached input. C used 11.8% less input, 20.9% less uncached input and 15.9% less elapsed time than D here. Compared with A, C used 4.8% more input and 86.1% more uncached input. Cache reuse differed widely. These counts cannot establish a price or a speedup.

## What the answers demonstrate

All four notices retained the Tuesday change and existing reservations. All four static reviews explained why removing and appending a duplicate changes the order only when another key is waiting. All four implementations passed signature checks and 75 calls each, including zero, seven-item boundaries, huge integers, Boolean and integer-subclass rejection. The four implementations were inspected before local execution.

Only the restart question separated the scores. All four answers checked cancellation separately and preserved the tick 86 endpoint. A and B observed the outgoing ramp. C and D also issued a fresh start after the repeated stop and explicitly rejected onset delayed to tick 88. Those are the two additional checks. A client can finish fading on time and still block a new start. If the sole target were fade duration and cancellation, all four would tie. Keep this as a test of restart eligibility.

## Limits and decision

C and D received the respective local review guide for the queue and the same historical incident for restart. The incident explicitly teaches a fresh start check. The runner supplied this evidence, so the result does not test autonomous discovery, actual edits, or the full previous workflow. The queue and restart mechanisms resemble earlier tests. One unblinded AI assessment and one response per condition cannot establish general quality or predict user edits. No human correction time was measured.

Keep self-contained tasks direct. Retain targeted state and restart checks. On a future change test with unseen, tool-enabled projects before expanding the default instructions. Evaluate successful use of records separately from supplying a hint.

## Replay

Pass an independent snapshot containing the old AGENTS.md, Agent, Scout and local review files. The original snapshot included working-tree edits beyond 58ef8005. A clean checkout of that commit may differ. The runner received additional input guards and import isolation after the trial. Each recorded prompt was verified against the selected files.

```sh
python benchmarks/reform.py --before .cache/onestep/reform/before
```

Preparation requires Python with PyYAML, Git and a fresh destination under the project cache. Adding `--live` sends the selected materials and synthetic tasks to the configured model service and consumes up to sixteen calls. Review content and obtain authorization first. The runner collects answers without executing them. Score the four frozen checks per task before aggregating.
