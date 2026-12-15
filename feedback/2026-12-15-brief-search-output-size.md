# Feedback: Brief search output is dominated by unbound source checks

- Date: 2026-12-15
- OneStep version used: 1d217a8, 562 entries
- Relevant skills/instructions: vegabond-knowledge, skills/vegabond-knowledge/scripts/search.py, agents/vegabond-agent.md (knowledge application checkpoint)
- Kind: problem
- Status: received
- Task context: Read-only research in a linked game project. The task surveyed the rendering knowledge entries and judged which ones could guide performance work.

## Expected and observed

Expected: a paired query with `--store each --brief` returns a list short enough to read several queries in one tool result, so the candidates can be compared before opening details.

Observed (AI observation): four queries with `--domain code --store each --brief --limit 6 --no-cache` in one shell call returned 57.6 KB. The host cut the result to a 2 KB preview. That preview held one result and most of it was the `caveats` text and the `source_checks` array for nine unbound registered sources. A single query with `--limit 3` returned 8.3 KB.

Impact: the first search pass gave no usable candidate list. A small filter script that prints only `id` values was written to read the results, and the searches were run again.

## Evidence and suspected cause

- Command shape: `python skills/vegabond-knowledge/scripts/search.py search --project <checkout> --query "<terms>" --domain code --store each --brief --limit 6 --no-cache`.
- The first result was `K-CODE-PERFORMANCE-MEASUREMENT`. Its brief row repeated each of its nine `SRC-UE-LAB-*` identifiers twice: once in the `caveats` sentence and once as a `source_checks` object with seven fields, all reporting `unbound` or `not_checked`.
- Suspected cause: brief mode keeps the full per-source check objects. For an entry with many registered sources that are not bound in the working project, these fields are larger than the summary itself. This was not confirmed by reading the script.
- Not checked: whether a flag already suppresses source checks, and how the size behaves for entries without registered sources.

## Suggested improvement

In brief mode, replace the per-source objects with one count per state (for example `sources: 9 unbound`) and drop the repeated identifier list from `caveats`. Keep the full objects for the non-brief output and for an explicit source request. A check: the same four-query call should fit within a few kilobytes and still show every returned `id`, `summary` and store.

## Review and verification

Maintainer fills during processing.
