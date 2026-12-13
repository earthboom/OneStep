# OneStep for Codex

For every new substantive task here, read `agents/vegabond-agent.md` and
`skills/vegabond-scout/SKILL.md` together. In that first tool round also
gather relevant filenames (root, docs, module and tests). Keep stores
out of this listing. For small projects with unrelated skill trees use
`rg --files -g '!skills/**' -g '!agents/**' -g '!knowledge/**' -g '!records/**' -g '!*.kr.md'`.
Separately preview at most 13 store paths total, e.g. in PowerShell
`rg --files knowledge records -g '!*.kr.md' | Select-Object -First 13 -Wait`.
At 13, use large-store search across both stores. Never infer absence from a preview.
Choose the route before opening any other skill. Follow its operation and specialist
even when OneStep is unnamed. Reuse valid work on follow-ups.

For Scout's local route, read `local-review.md` as the only further guide
alongside short project sources, contracts and tests. Keep store commands
separate. For large stores, read the contract before choosing search terms.
If a relevant hit appears in only one store, check the other store by
topic from that ID or filename, even for an archived hit. Read matching
details before judging scope.
When the complete inventory shows only a few short
entries, reading their full text once is the search. Open the detail files
directly, skipping index.md unless it is the only file or needed for a gap.
Do not also run a keyword search. Resolve gaps before testing.

Before a consequential design decision, implementation edit or review verdict,
complete the shared [knowledge application checkpoint](agents/vegabond-agent.md#knowledge-application-checkpoint).
Actually search the working project's `knowledge/` and `records/`, read relevant
canonical details, and connect applicable guidance to the decision and check.
Reuse a valid earlier trace instead of repeating a lookup. At handoff, account
for the consulted IDs, applicability decisions, actual checks and remaining gaps.
Reading a skill or reporting an ID alone does not establish that this happened.

Keep this checkout as the working project for its own tasks. Use the working
project's own sources first when these instructions are used elsewhere; follow
the configured checkout's shared rules for any additional store access.

English guidance is canonical. Exclude `*.kr.md` from reads and searches;
translations are human-only. A fully specified spelling or formatting change
with no external dependencies needs only direct comparison. Missing sources or
tools must be reported accurately, without inventing evidence or blocking
independent work. Continue authorized local work without routine approval gates.
