# Practical first answers

Use this pilot to decide which tasks merit the extra context of OneStep. Compare seven new tasks, one paired first answer per task. The files in [the case set](practical_blind.json) include the Korean requests, ordinary evidence, length bounds and six binary checks per task. The two Python tasks deliver source text. The other five deliver a review, operating plan, design, handover card and fiction scene. They do not modify real projects or contact services.

## Pilot on 2026-12-16

[Comparison chart](results/2026-12-16-practical-blind.png) · [Ratings, answers and costs](results/2026-12-16-practical-blind.json)

At commit `c3e5be06`, the ordinary project met 37 of 42 checks. OneStep met 38. Both yielded four ready answers, two requiring local edits and one requiring substantial revision. OneStep gained a review point for reporting the approval history after failure and a planning point for conditioning the comparison on similar demand. It lost a handover point for including the retired command in a warning. The gap widens to two if the warning is accepted. If review history is considered implicit, the original one-point gap disappears. Both designs lacked a frame-level version pin. Both plans missed the repair bottleneck and closing-time capacity.

New input increased from 39,704 to 66,197 tokens. Total input rose from 622,199 to 626,110 and output from 12,139 to 13,749. The direction of the new input difference varies by task. Cache behavior and host overhead vary. The sample does not establish an overall advantage. Investigate the cost of loading guidance on tasks that were already successful, especially short writing and self-contained implementation. Keep the review evidence and demand checks in any follow-up.

## Make the comparison

Run from the repository root with the [prepared runtime](../tools/codex_cli.md). Omit `--live` to prepare only. Live consumes model usage for fourteen calls. Both arms use the same model, launcher, read-only policy, request and ordinary files. A is an ordinary Git root. B adds the tracked checkout's instructions, agents and skills at HEAD, plus two empty indexes. No answer key, synthetic incident or benchmark rubric is supplied to either model. The comparison is about project guidance under the same user environment. Machine-wide Codex settings may affect both arms.

```powershell
$py = ".cache/onestep/python-win/Scripts/python.exe"
& $py -B benchmarks/practical_blind.py --live
```

Retain the printed folder and plan digest privately. Two lanes process different tasks. Each pair runs sequentially in fresh repositories and the first condition alternates across the shuffled cases. An incomplete matrix cannot be reported. Investigate failures separately. Never select a better second answer.

## Rate without the key

Give the rater only `blind.json` and the case set. Keep the plan, key, logs, usage and trial directories away from the rater. Review the four code answers for safe execution first. The following explicit step runs reviewed Python in the Codex read-only sandbox with isolated imports and a timeout. Stop if a submission is unsafe. A single enclosing Markdown fence can be removed for execution only. Retain the original format when marking the sixth check.

```powershell
& $py -B benchmarks/practical_score.py $folder probe-reviewed-code
```

Write `ratings.json` in that folder, keyed by every opaque label. Each value has `checks` (six integers, 1 for met and 0 for missed), `repair` and a short `reason`. For code copy the five behavioral results in order. For prose use the task evidence, not preferred wording. Count Unicode code points including internal newlines, excluding the final line ending. Assign repair 0 for ready, 1 for a local edit, 2 for substantial revision and 3 for replacement. This estimates editing burden, not minutes of observed human labor. One rater can infer style. For stronger evidence have a separate rater work from the same packet before revealing the key.

```powershell
& $py -B benchmarks/practical_score.py $folder lock
& $py -B benchmarks/practical_score.py $folder reveal $planHash $lockHash
```

Keep the printed lock digest. Reveal verifies matched sources, events, final messages, probe hashes, labels and locked ratings. It creates a private `result.json`. Inspect any exposure of methods, missing guide reads or failing commands. Review for private information before publishing. A public result may add a date and observations. Use `benchmarks/practical_chart.py <result.json>` with Python and Pillow to draw a PNG. Pass `--regular` and `--bold` with local Korean font files outside Windows.

Compare checks, repair categories, total input, cached and new input, output, and elapsed seconds per response. Times sum concurrent sessions and include launcher overhead. New input is total minus cached. Guide counts match whole whitespace-normalized documents in a single command output. They do not prove reasoning. With seven pairs, interpret task-specific differences as leads for fresh tests. Once published, reuse these prompts as regression cases only.

## Check the duplicate approval path

The six historical checks for `proof` can give full credit for recommending a guard without reproducing the duplicate. When assessing this defect, keep the original score comparable and report two separate observations alongside it.

- Before revealing the labels, look for the outer approval, resubmission of the same version **inside** its publish callback, another approval before return, and two publications or two entries in the approval history. A proposed fix alone leaves the reproduction missing.
- After locking the ratings, inspect the executed commands and results. Record a direct retry separately from a retry after resubmission. A newer version exercises replacement. A direct retry sees no pending request and can return false even in the defective implementation. Count the reproduction only when the same-version resubmission actually produced the duplicate. Mark unavailable execution evidence as unknown.

The offline test `ProbeTests.test_proof_duplicate_requires_resubmission_inside_callback` checks both branches of the intentionally defective fixture. It cannot establish what the model ran. See the [paired results](results/2026-12-16-duplicate-review.json) and [comparison chart](results/2026-12-16-duplicate-review.png).
