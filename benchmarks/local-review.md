# Token use in local reviews • 2026-12-12

[Previous](results/2026-12-12.json) · [New report](results/2026-12-12-local-review.json) · [Korean chart](results/2026-12-12-local-review.png) · [Trial protocol](README.md)

The original public CLI events showed multiple entire skill reads during short local assessments. One fiction review loaded the same 21,051-character guide twice. [Scout](../skills/vegabond-scout/SKILL.md) now selects the [local review procedure](../skills/vegabond-review/references/local-review.md) for bounded, read-only assessments. It keeps both stores, original sources, applicable details, counterexamples and specialist checks. Wider decisions, edits and missing expertise still use the full procedures.

The new session requested gpt-6-sol for the same five tasks and three conditions in the same order. The protocol, runtime, runner and scorer fingerprints match. Only the agent, Scout and the new review guide differed in the prepared files. Guidance changed from `1e6468b3960a` to `4e922ebe8b06`. Data, wording and scoring stayed fixed.

| Arm | Passed | Requirements met | Uncached input | All input + output |
|---|---:|---:|---:|---:|
| A · project only | 4 → 4 | 14 → 16 | 12,485 → 12,714 | 389,377 → 407,875 |
| B · empty stores | 4 → 5 | 16 → 17 | 72,464 → 55,252 | 828,358 → 616,979 |
| C · prepared stores | 4 → 5 | 16 → 17 | 88,217 → 43,163 | 755,304 → 721,856 |

Each row totals five tasks and 17 checks per run. B and C together used 38.75% less uncached input (160,681 → 98,415), 15.46% fewer tokens including cached input and output (1,583,662 → 1,338,835), and 4.66% less output (22,661 → 21,604). Both passed the item-level check below. Neither introduced a critical error or a wrong transfer. A also improved on two checks. Attribution remains uncertain.

All eight substantive OneStep sessions opened the local review guide. Public shell output fell from 656,386 to 262,277 characters across B and C, counting the lengths of completed command outputs. Character counts describe tool traffic only. Both code reviews ran the ordinary test, reproduced the delay, named the missing test sequence and checked cancellation and the next playback cycle. C opened both relevant entries and rejected the incompatible incident. All spacing answers were exact with no commands.

Savings varied. B's code review used 17,586 → 22,254 uncached tokens despite much shorter command output. Spacing rose by 12 and 3 uncached tokens in B and C. C's total input plus output increased on code review and planning. B's fiction review still read both long fiction references. Three Git ownership warnings were recovered. Review public results before relying on an automated comparison.

## Reproduction

Run a complete suite and rate each trial under the original protocol. Keep raw events local. Use the printed directory as `$run` and the prepared interpreter as `$py`.

```powershell
& $py -B benchmarks/report.py $run --baseline benchmarks/results/2026-12-12.json
& $py -B benchmarks/check_savings.py benchmarks/results/2026-12-12.json "$run/report.json"
```

The [additional check](check_savings.py) requires B and C each to preserve every previously satisfied requirement, introduce no critical error or wrong transfer, and reduce both uncached input and aggregate input plus output. A is an untreated control. It lists individual uncached increases even when the total falls. Exit codes are 0 for meeting these conditions, 1 for a missed condition and 2 for invalid or incompatible evidence. This is a descriptive check for this sample.

K-PLAN-EXPERIMENT-DECISION informed the fixed comparison. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed public event inspection. No Claude-specific mechanism was assumed. K-SHARED-INCIDENT-RETRIEVAL informed the incompatible-case check. K-CODE-AI-CHANGE-QUALITY informed the test that swaps one satisfied requirement for another while keeping the same pass and omission counts.

An AI evaluator could see conditions. The five tasks were known during development. This is one run per condition with variable caches and a shared host. Some automated tests overlapped the run, so timing is secondary. No broad claim about other domains, unseen tasks, actual fees or independent repeatability is warranted.
