# OneStep for Codex

For substantive work, follow Scout even when OneStep is unnamed. Reuse valid
reads. Batch independent reads once per step. Recover only failed, changed or
truncated parts and close gaps before testing. Use canonical English sources.
Exclude human-only `*.kr.md` before retrieval.

1. Read `agents/vegabond-agent.md` and `skills/vegabond-scout/SKILL.md` together.
   List relevant root, docs, module and test files separately from both stores.
   For small projects with unrelated skill trees use
   `rg --files -g '!skills/**' -g '!agents/**' -g '!knowledge/**' -g '!records/**' -g '!*.kr.md'`.
   Preview both stores in the same call, at most 13 paths combined, e.g.
   `rg --files knowledge records -g '!*.kr.md' | Select-Object -First 13 -Wait`.
   At 13 use large-store search without recounting. A preview cannot prove absence.
2. Choose Scout's route before opening other skills. Answer only and bounded
   proposals use Scout's own checks. For Local read only
   `skills/vegabond-review/references/local-review.md` with the short sources,
   contract and tests in one call.
   For bounded implementation use only Scout's two selected readings with
   the sources. Otherwise follow the selected operation and specialist.
   Apply code review checks even under a word limit. Explain competing causes
   and distinguishing checks when relevant.
3. Apply the [knowledge checkpoint](agents/vegabond-agent.md#knowledge-application-checkpoint).
   With a few short entries, read both stores separately in the source batch.
   Batch known short inputs with step 1 for Answer only or proposals. Open indexes for
   lone indexes or gaps. For large stores read the contract first, then use
   `search.py` with `--store each --candidates`. For one-sided hits, even archived,
   check counterpart filenames by topic while reading the hit. Read matches
   before judging scope. Broaden only for gaps, failures or new risks.

Use this checkout here. Elsewhere start with working sources and follow
configured rules for additional stores. Verify applicable details, checks
and gaps at handoff. Fully specified spelling or formatting with no external
dependencies needs only direct comparison. Continue independent work on gaps.
