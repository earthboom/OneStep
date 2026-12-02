# Feedback: Adding one knowledge entry still requires retranslating the whole domain catalog

- Date: 2026-11-27
- OneStep version used: aba063e with uncommitted working-tree changes from other sessions
- Relevant skills/instructions: skills/vegabond-knowledge/references/storage.md (Refresh and validate catalogs, save order)
- Kind: problem
- Status: received
- Task context: Game project implementation task; one new code-domain knowledge entry saved at handoff

## Expected and observed

Expected: saving one new knowledge entry costs roughly the entry, its translation, build and check.

Observed: `build` rewrote `knowledge/code/index.md` (about 54 KB, 53 rows) for one added row. The save order then requires regenerating the human translation of that whole catalog from English without reading the old translation. A delegated agent did this in about 6 minutes and about 164,000 tokens, more than the rest of the save combined. `check` then passed with 0 errors and 0 warnings.

This repeats the concern in `2026-11-25-full-catalog-retranslation-cost.md`; this report adds a second occurrence and a measured cost, not a new cause.

## Evidence and suspected cause

- Instructions were followed: entry and translation written, `build` listed `knowledge/code/index.md` in `catalogs_written`, the full translation was regenerated from English, `check` passed.
- The translation agent reused a script keyed by entry ID to assemble the output, which suggests the per-row content is stable and only changed rows need new translation work.
- Suspected cause: the rule forbids reading the previous translation, so unchanged rows cannot be reused, and the cost grows with catalog size rather than with the change.

## Suggested improvement

Let `build` emit a translation work list of only added or changed row IDs and have a helper splice translated rows into the Korean catalog by ID, with `check` verifying that every row ID in the English catalog appears once in the translation. A check that would distinguish the improvement: adding one entry to a 50-row catalog produces a translation diff limited to that row plus header counts.

## Review and verification

Maintainer fills during processing.
