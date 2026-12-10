# Feedback: Whole-catalog retranslation for one new entry recurred a third time

- Date: 2026-11-30
- OneStep version used: 30f5877 with uncommitted working-tree changes from other sessions
- Relevant skills/instructions: skills/vegabond-knowledge/references/storage.md (Refresh and validate catalogs, save order); feedback/2026-11-25-full-catalog-retranslation-cost.md; feedback/2026-11-27-catalog-retranslation-cost-recurrence.md
- Kind: problem
- Status: received
- Task context: Game project defect task held before code changes; one new code-domain knowledge entry saved at handoff

## Expected and observed

Expected: saving one new knowledge entry costs roughly the entry, its translation, build and check.

Observed: `build` listed `knowledge/code/index.md` in `catalogs_written`. That English catalog is about 63,000 characters with 60 rows, and the save order requires regenerating its whole Korean translation from English without reading the old one and without row-level patching. The new detail and its translation were about 6,000 characters. The catalog retranslation was larger than the rest of the save by an order of magnitude and was delegated to a subagent to keep the main context usable.

## Evidence and suspected cause

Same mechanism as the two earlier reports: the rule forbids reading the old translation and forbids script insertion of rows, so the only compliant path is a full retranslation whose size grows with the domain. This occurrence adds that the domain grew to 60 structured entries since the earlier reports, so the cost keeps rising with each save. Instructions were followed; the cost is a property of the rule, not a skipped step.

## Suggested improvement

See the earlier reports. One additional option: let the catalog helper emit the Korean catalog rows from each detail's `.kr.md` header lines (title, summary, scope) without the agent reading them, so the agent only translates the hand-written prose outside the managed markers. A check: after one new entry, the translation work should be proportional to that entry, not to the domain size.

## Review and verification

Pending maintainer review.
