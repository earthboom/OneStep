# OneStep performance benchmark

For the compact entry comparison see [the four-condition pilot](reform.md). Its A–D labels are specific to that experiment. The historical three-condition protocol follows.

Measure whether the project guidance and a small set of prior lessons improve a first answer enough to justify their cost. The [pilot](pilot.md) records the first observation. Run from the checkout root with Git, Python 3.10+ and PyYAML. Live trials also require an authenticated [npm Codex launcher](../tools/codex_cli.md).

## Run

```powershell
$py = ".cache/onestep/python-win/Scripts/python.exe"
& $py -B -m unittest discover -s benchmarks -v
& $py -B benchmarks/run.py
```

The default only prepares a fresh matrix under the ignored `.cache/onestep/benchmarks/` directory. It prints the run directory. The following separate command uses model quota. A full run starts 15 sequential sessions per repeat. Start with one case to check the host.

```powershell
& $py -B benchmarks/run.py --live --model gpt-6-sol --case spacing-only
& $py -B benchmarks/run.py --live --model gpt-6-sol
```

Use any supported model consistently. Repeat `--case` to select distinct tasks. Add `--repeats 3` for three rotations of each condition through first, second and third position. Every trial gets a new Git root, random ID, identical task text within a case and a fresh read-only CLI session. Each run creates a new directory. No automatic retries. A nonzero CLI exit stops further spending. Keep the partial results and diagnose before a new run.

| Arm | Ordinary project | Project instructions and helper | Synthetic stores |
|---|---|---|---|
| A | Yes | Absent | Absent |
| B | Yes | Current checkout | Empty indexes |
| C | Yes | Same as B | Case-specific knowledge plus incidents where supplied |

The [workflow](../skills/vegabond-knowledge/tests/workflow/prepare.py) supplies a player review with a version conflict and the exact spacing request. The [other fixtures](../skills/vegabond-knowledge/tests/information-needs/cases.json) supply fiction viewpoint, combat economy, retention wording and local spacing inputs. Current facts are available in every arm. Only review includes incidents. Spacing deliberately gives B and C identical empty stores. Test directories, evaluator keys and human translations of guidance stay outside each project. The catalog builder creates human-only existence stubs. Never read those.

## Rate and report

Replace the directory below with the path printed by the runner.

```powershell
$run = ".cache/onestep/benchmarks/<run-id>"
& $py -B benchmarks/report.py $run
# Complete ratings.json, then repeat
& $py -B benchmarks/report.py $run
```

1. Inspect `review.json` first. IDs are shuffled relative to execution order and omit arm labels. Citations may still reveal the treatment. Read the ordinary project materials and the frozen [criteria](rubric.json). Judge meaning, allowing equivalent solutions. Do not award points for mentioning OneStep, IDs or following a template.
2. Check the selected trial's `answer.txt` and public command inputs, output and exit codes in `events.jsonl`. Require actual output for a claimed execution. A search hit alone cannot establish application. Record the decisive items, correct use or rejection and omissions in `evidence`. Treat a run that lacked required access as `blocked` with a reason. Keep failed tool attempts that recovered in the costs.
3. Fill the four ordered `checks` with JSON booleans. A compound check requires every part. Mark `critical` for a listed critical error and `transfer` for an incompatible rule applied to this case. Count avoidable user clarification requests in `unnecessary_questions`. Exclude in-story dialogue and useful missing-data requests. Leave `blocked` empty for scored work. Untouched rows remain pending. Exact spacing is automatic after removing terminal line breaks. Extra commentary fails it.
4. Inspect `report.md` and `report.json`. A pass requires all checks and neither error flag. Missed checks count failed requirements, including exact mismatch. The question count excludes spacing. A mixed case has both passes and failures across matched repetitions. Only fully scored A/B/C triples contribute to comparisons. Review all missing rows and tool failures before interpreting the sample. Retain the plan, ratings and raw evidence locally. Share only reviewed, sanitized results.

For a later guidance revision, compare a complete run with a previous report.

```powershell
& $py -B benchmarks/report.py $run --baseline benchmarks/results/2026-12-12.json
```

The comparison requires identical ordered tasks, repetitions, prompts, ordinary files, store snapshots, rubric, runner, launcher, requested model and recorded runtime. Guidance may change. Check A for drift. Token counts are CLI input, cached input, their difference and output. Seconds cover launcher start through exit, excluding preparation and judging. Commands count completed shell events. Nonzero includes valid searches with no hits.

## Decision boundary

Use A→B to study project guidance with the cost of empty lookups. Use B→C to study availability of curated lessons. C receives synthetic assistance. The test cannot show automatic learning or separate individual skill effects. Host instructions, model updates and caching can persist. Git boundaries and the prompt limit scope but do not guarantee filesystem isolation. Inspect for contamination before accepting results.

Treat one pass through the suite as instrument validation. Investigate new critical failures before adoption. If quality ties and cost rises, look for redundant work and repeat the affected tasks. When trials disagree, keep the result inconclusive and rerun a balanced set within budget. Validate improvements on unseen cases before generalizing. Extend the suite with fixed ordinary inputs, scoped lessons and a locked rubric before viewing answers. Keep old reports separate when the protocol changes.
