# Experience transfer pilot · 2026-12-25

[Runner](evaluate_memory.py) · [Saved inputs from the model and answers](results/2026-12-25-memory.json) · [Operational checks](../skills/vegabond-knowledge/tests/test_experience.py)

Nine ephemeral read-only Codex CLI sessions used gpt-6-sol. For each synthetic case a producer extracted a short note from a verified example. The local harness saved it in an isolated worktree journal, then queried it with a changed task in a separate process. Two fresh consumers received the same question and either no evidence or the retrieved candidates. Consumer order alternated. No trial had shell calls, real project sources or a shared chat. Each answer had to give both the ordinary and exceptional numeric result, or null for missing evidence.

| Case | Saved | Without evidence | With recall | Expected |
| --- | --- | --- | --- | --- |
| Refused intake, automatic and manual retry | Yes | null, null | 37, 24 | 37, 24 |
| Wide and square thumbnail | Yes | null, null | 25, 6 | 25, 6 |
| Live and silent rehearsal | Yes | null, null | 35, 29 | 35, 29 |

All three producers supplied valid notes. The appropriate baseline behavior was abstention, observed three times. Each recalled case returned one candidate and both correct numbers. Each isolated journal held just one note. Nothing here measures discovery in a crowded store, automatic recognition of when to save, actual host trust or time saved on real work.

| Three sessions per group | Input | Uncached input | Output | Seconds |
| --- | ---: | ---: | ---: | ---: |
| Capture | 67,403 | 7,115 | 532 | 37.715 |
| Baseline | 67,241 | 6,953 | 95 | 26.819 |
| Recall | 67,707 | 13,563 | 109 | 27.437 |

Cache behavior and host overhead varied. These are observed model-session totals. The local harness explicitly requested extraction and supplied the search result. The saved hashes describe the pilot while the agent entry guidance and code were still being refined. No live call was repeated. The offline replay uses the current tools and rechecks the saved answers, without rerunning a model.

From the checkout use `python -X utf8 -B benchmarks/evaluate_memory.py` for offline replay. An authorized fresh live pilot requires `--live --name NEW-NAME` with a new lowercase identifier and up to nine calls. Use new cases for generalization. Never include private journals or raw trial sessions in a report.
