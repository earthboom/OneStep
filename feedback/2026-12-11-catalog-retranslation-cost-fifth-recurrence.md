# Feedback: Full catalog retranslation recurred for a one-row date change

- Date: 2026-12-11
- OneStep version used: f7b089c (working tree had other uncommitted edits)
- Relevant skills/instructions: skills/vegabond-knowledge/references/storage.md (Refresh and validate catalogs; save order), agents/vegabond-agent.md (never read *.kr.md)
- Kind: problem
- Status: received
- Task context: bug fix in an Unreal Engine game project; at handoff the agent updated one existing code knowledge entry with implementation and run evidence

## Expected and observed

Expected: updating one existing entry costs roughly the size of that entry and its translation.

Observed: the entry's new evidence required moving `checked_at` to the new check date. That one header field changed one catalog row's status/date column, so `build` rewrote `knowledge/code/index.md` (about 97 KB, 87 rows). The save order then required regenerating the whole Korean catalog. A delegated subagent did it (about 205k subagent tokens, about 6 minutes) for a one-row date change. Same concern as the 2026-11-25, 2026-11-27, 2026-11-30 and 2026-12-10 reports; filed as a recurrence with a new trigger: no new row, no changed summary, only a date.

## Evidence and suspected cause

- `catalog.py build --store knowledge --domain code` reported `catalogs_written: ["knowledge/code/index.md"]`; after regeneration `check` passed with 0 errors and 0 warnings (both catalog files 105 lines, 89 table lines).
- The changed column holds an ID-like status and an ISO date, which need no translation at all.
- Suspected cause: as in the earlier reports, the Korean catalog is one monolithic human translation; even untranslatable columns force a full regeneration.

## Suggested improvement

At minimum, let the helper copy untranslatable columns (ID, keywords, status, checked date, detail link) into the Korean catalog itself, so a change limited to those columns needs no agent translation. The broader direction from the earlier reports still applies. Check: changing only `checked_at` of one entry should leave no translation work.

## Review and verification

(maintainer)
