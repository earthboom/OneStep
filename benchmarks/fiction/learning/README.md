# Learning from wuxia readers

Run inside a OneStep task when asked to learn from reception. The agent finds sources, predicts, interprets and writes. [learn.py](../learn.py) handles local registration and comparison with Python's standard library. No account, model update, automatic publication or scheduled worker is involved. The saved cases and conditional lessons are the memory for later runs.

## Start here

See the [Korean pilot record](wuxia/pilot.md) for source coverage, corrections to two reusable briefs and limits on the interpretation of each comparison.

For a continuation, use [the latest candidate](wuxia/next/lesson.json) and pick a new work. The prior question about a hero's old ambition remains open. See [the first candidate](wuxia/first/lesson.json). Use one question per trial. For an ordinary drafting request leave the lab closed.

The exposed starter set contains three [study cases](wuxia/study.json) from [the catalog](wuxia/works.json). One reader of 무당마검 separates the cost of entry from the pleasure of later growth. The 무림서부 recommendation connects the setting to everyday conduct. The 절대회귀 entries distinguish appreciating dialogue from accepting how the plot serves the lead. Treat each as a prompt to look for a counterexample.

Replay both recorded comparisons from the checkout root.

```powershell
$tool = "benchmarks/fiction/learn.py"
$w = "benchmarks/fiction/learning/wuxia"
python -I -X utf8 -B $tool verify "$w/first/run" "$w/first/reviews.json"
python -I -X utf8 -B $tool verify "$w/next/run" "$w/next/reviews.json"
```

## One new round

1. Create a sibling folder for the round. Choose the work and a sampling rule **before** looking at reactions. Prefer an authorized excerpt. Record the title, author, edition, public locator, coverage and a short original description following [this input](wuxia/next/works.json). Use stable IDs and separate study and test works. Check every prior catalog for aliases, works by the same author, adaptations, sequels and shared universes. Keep related material in the same split. The tool detects exact ID and URL reuse and normalized title reuse in the current and immediate source catalogs. Review earlier rounds yourself.
2. Prepare the packet. The optional lesson comes from a verified sibling run with reviews.json. It must cite an observed work/axis. Preserve its exception and protected strength. Use only prompt.json for a masked predictor. Source collection in the same session exposes identity. Mark synopsis-seen or excerpt-seen. If reactions were seen, use replay. Discard a contaminated holdout from performance claims. Study always uses replay.
3. Write [predictions](wuxia/first/forecast.json) for every assigned work. Name a specific expected reaction and a plausible rival reading. Use one sign per work and axis. Lock before seeking reviews. In a solo session proceed without user scoring. Keep the writer's judgment separate from outside readers.
4. Search for direct reader accounts. Prefer independent reports of the same passage. Record the coverage of a volume or series when that is all that exists. Include praise and objections. Inspect the same preselected range regardless of prediction. Keep a dated sampling note, unavailable pages, exclusions and counterevidence. Paraphrase separately with URL, distinguishing locator and scope as in [these observations](wuxia/next/reviews.json). Keep reviewer handles, full text and private data out. Exclude ratings alone, promotional copy, generated summaries, adaptations and reposts. No usable review for a work leaves the run pending. Never invent an observation.
5. Reveal once, verify and examine the reasons. Write down what would overturn the lesson. A new lesson.json needs a source in the form id/axis, a change, a strength to protect and an exception. Keep it provisional. Link the latest choice here when continuing. Keep old inputs intact.

```powershell
# Set $round to a new folder with works.json. Use a fresh run directory.
$round = "$w/round-03"
python -I -X utf8 -B $tool prepare "$round/works.json" "$round/run" --lesson "$w/next/lesson.json"
# Write forecast.json before opening reviews.
python -I -X utf8 -B $tool lock "$round/run" "$round/forecast.json" --exposure excerpt-seen
# Gather reviews.json only after the lock succeeds.
python -I -X utf8 -B $tool reveal "$round/run" "$round/reviews.json"
python -I -X utf8 -B $tool verify "$round/run" "$round/reviews.json"
```

All paths are local. Each output is exclusive. Fix rejected inputs before their first successful registration. Preserve any partial or invalid run and use a new directory with disclosure after an interruption. Verification recomputes the report and compares local hashes. It cannot prove source authenticity, sequence, isolation or protection against coordinated edits.

## Interpret the results

Use premise for the concept, entry for getting oriented, character for motives and choices, relationships for interactions, craft for occupational know-how, dialogue for speech, combat for martial action, world for the setting, pace for perceived speed, causality for plausibility and payoff for the reward of a setup. Use positive and negative for the expressed response to that aspect. Give the same review one locator across all its observations.

Aligned and opposed compare direction only. Mixed retains both signs. Unknown means no matching observation. Keep unpredicted aspects and repeated opinions visible. One review can produce several rows. Check scope, cause and the reader's precise claim by hand. A match on premise says nothing about opening a first volume. Never turn silence, online popularity or a different reading stage into an accuracy score.

## Move into writing

Use an original situation with different roles, setting and means of resolution. The [first lesson](wuxia/first/lesson.json) doubles as a [paired trial](../README.md) plan. The [practice text](wuxia/first/practice.txt) and [self-prediction](wuxia/first/practice-note.json) are a single exposed attempt. The lesson about combat in the next round is still a question.

```powershell
python -I -X utf8 -B benchmarks/fiction/trial.py prepare "$w/first/lesson.json" .cache/onestep/wuxia-practice
python -X utf8 -B -m unittest discover -s benchmarks -p "test_fiction*.py"
```

For an improvement claim use new paired prompts, equal budgets and independent first attempts. Preserve the baseline and transfer result, blind order, first impressions and failed attempts under the existing benchmark contract. Look for the intended effect without losing the protected strength. Log reader disagreement and let contrary cases retire a candidate. Without independent evidence keep self-review exploratory. Keep the personal taste of the author, public reception and performance on original fiction separate. Do not change production craft rules from these pilots.
