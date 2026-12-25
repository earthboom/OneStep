# OneStep performance benchmark

The [experience pilot](memory.md) tests saving, finding and applying a decision across fresh sessions. Replay the nine saved synthetic observations offline with `python -B benchmarks/evaluate_memory.py`.

The [five-condition pilot](transfer.md) separates solving the task, using specialist guidance, finding a scoped record and receiving the same record directly. See the [15 answers and usage](results/2026-12-25-transfer.json). The [case file](suites/transfer.json) contains the grading keys and stays outside trial projects.

## Run

Run offline from the repository root with Git, Python 3.10+ and PyYAML. The [runner](transfer.py) reuses [project snapshots and execution](run.py) and [evidence verification](report.py). Keep plans and raw sessions in the ignored local cache.

```sh
python -B benchmarks/transfer.py
python -B -m unittest discover -s benchmarks -p test_transfer.py
python -B -m unittest discover -s skills/vegabond-knowledge/tests
python -B portable/test_link_project.py
```

The full offline command is `python -B -m unittest discover -s benchmarks -v`. On Windows use a Visual Studio developer shell for compiled coverage. Live tests require a separate explicit `--live` invocation, an authenticated [CLI](../tools/codex_cli.md), approved inputs and budget. Each five-condition repeat starts 15 sessions. A new experience pilot starts nine.

## Rate and report

Check typed output, missing fields, unsupported labels, observed tool output, wrong-version transfer, time and uncached input separately. Retain failed attempts. Exclude infrastructure failures only from the specific comparisons they invalidate. Record real correction time or user acceptance only when observed.

## Regression map

- [Duplicate stop](../records/code/R-CODE-UE-MUSIC-STOP.md) → [restart case](reform.py) and [Korean symptom checks](../skills/vegabond-knowledge/tests/test_lookup_contract.py). Distinguish endpoint preservation, fresh start and cancellation. Reuse only under a matching contract.
- [Brief ordering](../records/code/R-CODE-AGENT-BRIEF-ORDER.md) → [lookup contracts](../skills/vegabond-knowledge/tests/test_lookup_contract.py). This checks discovery of a historical Claude Code incident, not adoption of that project's rule.
- [Large-world jitter](../knowledge/code/K-CODE-RTR-CAMERA-RELATIVE.md) → [positive queries and distractors](../skills/vegabond-knowledge/tests/test_auto_lookup.py). A match is a diagnostic candidate. Verify actual coordinate magnitude and precision before changing code.

## Decision boundary

Keep historical protocols separate. The [original three-arm guide](legacy-abc.md), [four-arm reform](reform.md), [holdout](holdout.md) and [first-answer comparison](practical_blind.md) retain their original labels and assumptions. Published tasks are regression fixtures. Use new tasks and frozen criteria to claim generalization.
