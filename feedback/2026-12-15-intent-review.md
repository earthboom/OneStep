# Feedback on unrelated change quotations

- Date: 2026-12-15
- OneStep version used: 1d217a81 plus working tree changes to intent_change and intent_review
- Relevant skills/instructions: vegabond-scout, vegabond-revise, vegabond-code, vegabond-review, agents/references/intent-review.md
- Kind: problem
- Status: received
- Task context: Compare revised instructions with a deterministic scheduling example before implementation.

## Expected and observed

AI observation. A capacity change should cite the instruction freeing reserved units. Giving it the exact quotation for a different queue change passed the original plan check. A valid substring can support the wrong field.

## Evidence and suspected cause

In tools/test_intent_change.py, test_clause_review_blocks_unrelated_quote_before_replay reproduces the old acceptance, then blocks the mismatched quote with intent_review before execution. Correcting the quote passes the runner and trusted audit. Removing the field mapping then fails. The original check verified membership in the turn. The added check compares a declared clause and field mapping.

K-CODE-ACTIVE-DESIGN-REVIEW and K-CODE-ACCEPTANCE-GLOSSARY informed the differing-case and threshold tests. K-CODE-AI-CHANGE-QUALITY informed the preserved behavior and legacy path checks. R-CODE-UE-EVIDENCE-PROXY and R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed the independent control and inspection of actual input fields. Engine specifics and the Suno transport incident do not apply. The nine related suites passed 128 tests and the portable kit passed 9. These fixtures do not measure live model accuracy.

## Suggested improvement

Keep the optional clause and field check. Independently review examples where both the mapping and the quotation are wrong in the same way. Measure false blocks as well as missed mismatches before widening automatic enforcement.

## Review and verification

Pending maintainer review of paraphrases, compound turns and jointly incorrect mappings.
