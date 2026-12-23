# Korean fiction benchmark v1

Use the [Korean operator sheet](README.kr.md). The Korean stimuli and response forms are test materials. Keep them verbatim. This is a standalone editorial exercise, independent of the CLI benchmark.

1. Select a row in [the deck](tasks.md). Predeclare the target, audience, protected strength, baseline, single change and budget on [the sheet](sheet.md). Use A for practice and reserve B for transfer. Both are public, with no claim of equivalent difficulty. If exposed during training, replace B with a fresh matched prompt before testing.
2. In fresh isolated sessions give each condition only the common instruction and the same single prompt. Hold model, context, tools and budget constant except for the declared change. Archive the first output verbatim, including failures. Default to one attempt per condition per prompt. Record missing outputs and deviations. Never select the best retry.
3. A coordinator assigns opaque IDs, keeps the key separate and reverses order across readers. Give readers only anonymous texts and the first part of the sheet. Lock each first impression before the next text. For surprises use different first readers per version, or flag second exposure. Record preference before revealing the task. Keep human observations separate from AI hypotheses.
4. Reveal the prompt and [criteria](criteria.md), retain masking and check every explicit constraint separately. For target and protected strength cite passages, consider another reading and mark supported, mixed, contradicted or insufficient. Preserve disagreements. Unmask after judgments. Report each prompt separately, including preference, ties, missing evidence and cost. Never average dimensions.
5. Treat a gain on A as local. Try the change on B under both conditions. Retain provisionally for this skill only if the target improves on both with no lost constraint or protected strength. Narrow on tradeoffs, reject repeated harm and defer on conflicting or missing evidence. Repeat with fresh prompts before generalizing. No sales, population or full serial claims.

For a dry run, read [two anonymous texts](read.md) before the [operator note](pilot.md). They illustrate the procedure and supply no independent trial data.

## Separate the measurements

For each condition keep the first delivery, a raw draft only if captured before review, a bounded unassisted edit of a fixed draft, and later reader-assisted revisions distinct. Evaluate judgment on the same unseen passages. Record a likely reading, strongest passage, possible failure and competing reading before any feedback. Allow neither, ties and unknowns. Compare support, misses and false alarms on assessable points only. No mention is unknown. Record who requested each necessary repair, optional taste change or new requirement. Report unassessed attempts, time and corrections across all assigned attempts. Silence is never approval.

For a fresh transfer comparison use the same intervention and a new situation. Also test a case where applying the lesson would hurt. For serials compare setup, choice and return in actual chapters, with one changed premise and an unrelated passage as a control. Keep the [existing reader sheet](sheet.md) separate from the private notes.

## Optional offline coordinator

Run [trial.py](trial.py) from the repository root with Python 3.10+. See [the example plan](example.json). The example is public and permanently exploratory. Prepare a private plan outside the writing context, including a frozen environment description, a single change, matched prompts and a budget. Only declare fresh for genuinely unseen material.

```text
python -X utf8 benchmarks/fiction/trial.py prepare benchmarks/fiction/example.json .cache/fiction-demo
python -X utf8 benchmarks/fiction/trial.py capture .cache/fiction-demo JOB text.txt note.json
python -X utf8 benchmarks/fiction/trial.py pack .cache/fiction-demo
```

Use a new directory each run. For each of the four jobs, give a separate writer only its prompt.txt under identical project guidance. Keep the transfer and key away from practice. Replace JOB with the folder name. Register the first UTF-8 text immediately, even on failure, with a private UTF-8 note like the following. Use a unique non-sensitive session alias.

```json
{"stage":"delivery","session":"run-a","isolated":true,"forecast":"Likely reading, passage, risk and alternative","deviation":""}
```

Stages are raw, delivery, self-edit, coached or failed. For failure supply the captured output (possibly empty) and reason in deviation. Use deviation for any exposure, budget or environment mismatch. Keep incomplete attempts. On interrupted writes preserve the folder and flag the run incomplete. Never replace an earlier result with a retry.

Only release individual numbered texts under pack/<pair>/1 or the reverse order under 2 after checking for identifying text. Keep both private.json files and capture notes private. No packets on a failed attempt. The tool checks hashes against local registrations and flags declared confounds. It cannot enforce session isolation, detect all leaks or certify honesty. Even awaiting-review means provenance checks and reader judgment are still due. It makes no model calls or quality claims. Run `python -X utf8 benchmarks/test_fiction_trial.py` to exercise the commands.

## Check that the conditions differ

Before distributing prompts, compare the instructions each writer will actually see, including loaded skills. For example, Fiction Design already asks what happens if a collaborator declines. To test that cue, freeze one shared baseline without it and add it once to the variant. Keep the working checkout intact. If both writers already received or used the cue, record no demonstrated contrast in the private deviation field. Retain the attempts as exploratory and defer attribution.

## Learn from published work

Use the [wuxia reception exercise](learning/README.md) to register predictions before reading reviews and to carry one tentative lesson into a fresh work or a paired writing trial.
