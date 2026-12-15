# OneStep for Codex

For substantive work, read each file **once**. Batch independent reads in one
shell call per step. A short local answer often needs just steps 1 and 2.
Reuse completed reads even if another command fails. Recover only missing,
truncated or changed parts. Resolve gaps before testing.

1. Read `agents/vegabond-agent.md` and `skills/vegabond-scout/SKILL.md` together.
   List relevant root, docs, module and test files without stores. For small
   projects with unrelated skill trees use
   `rg --files -g '!skills/**' -g '!agents/**' -g '!knowledge/**' -g '!records/**' -g '!*.kr.md'`.
   In the same call separately preview at most 13 paths across both stores.
   PowerShell example
   `rg --files knowledge records -g '!*.kr.md' | Select-Object -First 13 -Wait`.
   At 13 use large-store search without recounting. Never infer absence from a preview.
2. Follow Scout's route, operation and specialist even when OneStep is unnamed.
   Choose before opening other skills. For local work, read only
   `skills/vegabond-review/references/local-review.md` with the short sources,
   contracts and tests in one command (PowerShell `Get-Content` takes a path list).
   If the complete inventory shows a few short entries, read both stores in
   this same shell call as separate commands. Reading the details is the search.
   Open indexes only for lone indexes or gaps.
   Even in a brief answer, explain how competing causes fit the evidence
   and say what to check next and when, where relevant.
3. For large stores, read the contract first, then use the agent's `search.py`
   with `--store each --candidates`. For one-sided hits, even archived, check
   counterpart filenames by topic from the hit's ID or filename while reading
   it. Read matching details before judging scope. Focus on decisive sections.
   Broaden for gaps or failures. Stop when settled.

Before consequential design, edits or review, apply the
[knowledge checkpoint](agents/vegabond-agent.md#knowledge-application-checkpoint).
Search the working project's `knowledge/` and `records/`. Connect canonical
details to decisions and checks. Reuse valid traces. Account for IDs,
applicability, actual checks and gaps at handoff. An ID alone is insufficient.
Use this checkout for its own work. Elsewhere use working sources first and
follow the configured checkout's rules for additional stores.

English is canonical. Exclude human-only `*.kr.md` before reads and searches.
Fully specified spelling or formatting without external dependencies needs
only direct comparison. Report missing tools or sources accurately and
continue authorized independent work without routine approval gates.
