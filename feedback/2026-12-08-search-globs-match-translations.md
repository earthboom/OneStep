# Feedback: A content search with a `*.md` filter returns human translations

- Date: 2026-12-08
- OneStep version used: d0807fa (working tree with uncommitted changes from other sessions)
- Relevant skills/instructions: user-level rule "never read, search, or load `*.kr.md` files in the OneStep checkout"; skills/vegabond-knowledge/SKILL.md; skills/vegabond-knowledge/references/storage.md
- Kind: problem
- Status: received
- Task context: read-only refactor survey in a game project, ending with saving four knowledge entries and rebuilding the code catalog; the agent searched the knowledge skill folder to find the catalog translation step.

## Expected and observed

Expected: a search for guidance text inside a OneStep skill folder returns only English canonical files, so the "never load translations" rule holds without extra care.

Observed: the agent ran a content search over `skills/vegabond-knowledge` with the file filter `*.md`. The filter also matches `*.kr.md`, so the result included matching lines (with context) from `references/storage.kr.md`. Translation content entered the context even though the agent never meant to open it. The agent noticed only after reading the result. Impact: a silent breach of the translation rule; in a benchmark or evaluation run it would contaminate the inputs the rule is meant to keep clean.

## Evidence and suspected cause

Minimal reproduction: in the checkout, run a content search for `catalogs_written|human translation` with path `skills/vegabond-knowledge` and glob `*.md`. Matches come from both `references/storage.md` and `references/storage.kr.md`.

Suspected cause: an instruction gap, not a failure to follow it. The rule says what not to read, but the guidance does not say how to search safely, and the most natural filter for "Markdown files" (`*.md`, `**/*.md`) includes translations. The feedback guide already says "Exclude `*.kr.md` from AI reads/searches", but that line sits in the maintainer section and gives no concrete filter.

## Suggested improvement

In the knowledge skill (search section) and the agent contract, state one concrete safe pattern for ad hoc searches, for example: add an exclusion glob `!*.kr.md` (ripgrep `--glob '!*.kr.md'`, or `grep --exclude='*.kr.md'`), or prefer the bundled `search.py`, which already skips translations. Check: the reproduction above with the suggested filter returns no `.kr.md` paths.
