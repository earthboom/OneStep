# OneStep transfer pilot · 2026-12-25

All 15 first answers solved the core questions. Both working autonomous lookups recovered the current label. The other autonomous trial could not launch its shell. This pilot shows retrieval of a specific fact under two working conditions. It does not establish a quality improvement over the baseline.

[Cases and expected outputs](suites/transfer.json) · [Runner](transfer.py) · [Sanitized answers and usage](results/2026-12-25-transfer.json) · [Offline checks](test_transfer.py)

## Method

One round of three fresh tasks per arm using gpt-6-sol and Codex CLI 0.163.0. Each ephemeral session used a fresh read-only Git project. Order rotated across tasks. The common instructions and task text were fixed. Each answer had to give three task fields and one exact project label or `unknown` if undocumented. The labels were synthetic. No real linked projects were included.

- A used the task alone. B added Agent and Scout. C added the relevant code review, planning or fiction guide.
- D added six searchable files with current and conflicting examples. E had the same files plus the correct note inline. For A–C, abstention was correct. D and E required the exact label. A right answer without tool evidence does not demonstrate autonomous retrieval.

## Results

| Arm / 조건 | Core / 본 과제 | All fields / 전체 | Input / 입력 | Uncached / 미캐시 | Output / 출력 | Seconds / 초 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 3/3 | 3/3 | 311,646 | 8,761 | 2,333 | 153.714 |
| B | 3/3 | 3/3 | 297,474 | 17,430 | 2,083 | 123.433 |
| C | 3/3 | 3/3 | 298,370 | 22,100 | 1,938 | 103.049 |
| D | 3/3 | 2/3 | 205,238 | 15,070 | 1,482 | 91.143 |
| E | 3/3 | 3/3 | 67,677 | 19,677 | 805 | 42.933 |

- **Gate.** After refusal the capacity returned to two but the key remained in the set. Retry returned duplicate instead of ok. D answered unknown for the evidence label. E supplied PINE-74.
- **Kiln.** The first batch could start only at 09:12. Completions at 09:26, 09:40 and 09:54 yielded 9 of 20 pieces, leaving 11 unfinished. D and E supplied INK-52.
- **Lantern.** The reader knew the name but Ara did not. Ara lacked the key. D and E supplied IVORY-16. No obsolete label was selected.

## Limits and recovery

The first D gate session used the npm CLI directly. Both shell attempts failed before launch with a registered Core error. The answer and cost remain in the table. Its failed evidence field is an infrastructure failure. It is excluded only from the two usable autonomous retrieval observations. The remaining 14 used the repository's [Windows launcher](../tools/codex_cli.md) with the same read-only policy. No model call was repeated. The original plan, trial inputs, answers, events, exit status and scores were checked locally. The runner changed to retain failed-tool evidence, with the original runner hash retained.

Token totals include host context and repeated tool turns. Cached input varied widely. Timings include launcher startup and shared machine load. These are observations, not price or speed estimates. Empty searches can return a nonzero code. D used the local shell over six synthetic notes, so this pilot does not measure the ranking algorithm, large-store discovery, actual edits, reader preferences or human correction time. The core tasks had a ceiling effect. Use unseen, harder cases requiring application of a decision on the next comparison.

## Replay

Run from the repository root with Python and PyYAML. Preparation creates a private plan under `.cache/onestep/benchmarks`. The following commands are offline.

```sh
python -B benchmarks/transfer.py
python -B -m unittest discover -s benchmarks -p test_transfer.py
```

Only `--live` invokes the configured model service. Each round consumes 15 calls and sends selected guidance and synthetic inputs. Review the material and obtain authorization before new calls. Compare the same suite, launcher and model settings, preserving failures. Do not reuse published cases for unseen evaluation.
