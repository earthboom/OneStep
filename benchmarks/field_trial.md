# First answers and successive implementation requests

[2026-12-16 results](results/2026-12-16-field.json) · [Chart](results/2026-12-16-field.png)

The first experiment compares the same CLI without project OneStep files (A) and with the previous guidance (B). C is the shorter draft with isolated callback controls. D adds the end-time and exception reporting checks and batches short inputs. C and D reuse the questions. Only the A/B labels were hidden from the AI rater. These cases are now public regression examples. Use new cases for another unseen comparison.

## First answers

Run from `benchmarks/` using an authenticated Codex CLI. Live runs consume model usage. Use a fresh disposable directory for each experiment. The runner uses a committed guidance snapshot plus the current overrides listed in `field_trial.OVERRIDES`, the local implementation guide when linked by Scout, and empty store indexes. No specialist answers or rubric are written to the disposable projects.

```sh
python -B field_trial.py ../.cache/onestep/field-new --live
```

Without `--live` this only prepares the plan. In a new run B denotes the current checkout. Preserve the printed plan and blind packet digests. Each case gets three separate read-only sessions per condition. Order reverses on repeat. Read only `blind.json` and the rubric in `field_cases.json` for scoring. Do not open the key or usage logs until the ratings are locked.

Write `locked.json` with the packet digest and all labels. For each answer record six 0/1 values in rubric order and a reason. Keep the digest of this file separately. For example, one entry would look like this.

```json
{"packet":"SHA256","ratings":{"LABEL":{"checks":[1,1,1,0,1,1],"reason":"The exception report omits the completion history."}}}
```

```python
from pathlib import Path
import field_audit, field_trial, practical_blind, run

root = Path("../.cache/onestep/field-new")
arms = {"A": {}, "B": field_trial.guidance(run.ROOT, practical_blind.revision())}
rows = field_audit.audit(root, "PLAN_SHA256", "LOCK_SHA256", arms)
run.save(root / "rows.json", rows)
```

All six checks must pass to count as ready. For review evidence, count the empty-message behavior (1), nested sequence and effects (2 and 3 together), and exception and retry state (4). Separately inspect command inputs and results for two fresh instances with the same initial ticket. The direct nested retry should return false with one delivery. In the defective fixture, resubmitting before the nested retry returns true with two deliveries and two history entries. A label alone is insufficient.

## Two consecutive revisions

Use a fresh folder for three Python projects per arm. Each second session receives the first request and edits that project's actual first revision. The hidden probe stays outside the workspace. Keep the sandbox active when evaluating generated code. Retain the probe and plan digests before executing.

```python
from pathlib import Path
import field_evaluate, field_project, field_trial, practical_blind, run

root = Path("../.cache/onestep/field-project-new")
arms = {"A": {}, "B": field_trial.guidance(run.ROOT, practical_blind.revision())}
probe = run.digest(field_evaluate.PROBE)
plan = field_project.prepare(root, arms, practical_blind.MODEL)
digest = run.digest(root / "plan.json")
print(digest, probe, flush=True)
field_project.execute(root, plan)
rows = field_evaluate.evaluate(root, digest, probe, arms)
run.save(root / "rows.json", rows)
```

The evaluator checks snapshot continuity, hashes and CLI turn usage, then runs seven groups per revision in a read-only sandbox. They cover fee boundaries, aggregation, duplicate handling, malformed rows, CLI output, clean failure and project regressions. The regression group checks that more than the two original tests run and pass. Inspect the README and retained tests separately. Passing these examples cannot establish that every policy is implemented.

## Reading the comparison

Report fresh input as total minus cached input. Keep total input, output and elapsed seconds separate. The reported times sum overlapping sessions. For implementation, `reads` counts complete guidance documents in command output. `review_sections` counts the entire Code review checks section, including when read inside the full guide. A heading alone does not count. These counts cannot prove the agent applied the checks. Use the acceptance results alongside them. Cache state and failed commands can affect costs. The December artifact includes first answers, ratings, selected probe output, execution digests, stage checks and variant differences. Raw sessions stay local.

Recorded digests refer to the applied D snapshot. Separate fiction guidance appended later is outside the experiment. The comparison used A/C for implementation and then D separately. The previous B implementation cost was never measured. For the archived four-arm chart run `python field_chart.py results/2026-12-16-field.json` with Pillow and Korean fonts. Run `python -B -m unittest test_field_trial` offline to check the runners.
