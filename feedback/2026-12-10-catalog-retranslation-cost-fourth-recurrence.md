# Feedback: Full catalog retranslation recurred for a two-entry save

- Date: 2026-12-10
- OneStep version used: 854d93f (working tree had other uncommitted edits)
- Relevant skills/instructions: skills/vegabond-knowledge/references/storage.md (Refresh and validate catalogs; save order), agents/vegabond-agent.md (never read *.kr.md)
- Kind: problem
- Status: received
- Task context: read-only refactor survey in an Unreal Engine game project; at handoff the agent saved two new code knowledge entries and extended one existing entry

## Expected and observed

Expected: saving a few entries costs roughly the size of those entries and their translations.

Observed: `build` rewrote the English `knowledge/code/index.md` (about 95 KB, 86 knowledge rows). The save order requires regenerating the whole Korean catalog from English; the rule against reading `*.kr.md` and the rule against inserting translated rows by script leave no smaller compliant path. A delegated subagent regenerated all 86 rows (about 150k subagent tokens, about 6 minutes) to add two rows. This is the same concern as the 2026-11-25, 2026-11-27 and 2026-11-30 reports; it is filed as a recurrence with a fresh size data point, not as a new concern.

## Evidence and suspected cause

- `catalog.py build --domain code` reported `catalogs_written: ["knowledge/code/index.md"]`; the follow-up `check` passed with 0 errors and 0 warnings after the Korean catalog was regenerated (both files 104 lines).
- Suspected cause: the catalog translation is treated as one monolithic human translation, while only row titles and summaries actually need translation; the generator already knows which rows changed.

## Suggested improvement

Same direction as the earlier reports: let the helper generate the Korean catalog from per-entry translated title and summary fields (for example read from each detail's own `.kr.md` header by the helper, not by the agent), or allow a helper-driven row-level update for changed rows only. Check: adding one entry to a large domain should not require translating unchanged rows.

## Review and verification

(maintainer)
