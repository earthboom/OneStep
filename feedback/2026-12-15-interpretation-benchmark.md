# Feedback on questions and unsupported restrictions

- Date: 2026-12-15
- OneStep version used: 1d217a81 and working preflight paragraph
- Relevant skills/instructions: agents/vegabond-agent.md, vegabond-scout, vegabond-review
- Kind: suggestion
- Status: received
- Task context: Handing off a brief after revised Korean instructions

## Expected and observed

Reduce premature questions while preserving the original scope. The new paragraph drew one unnecessary question versus thirteen, but strict review flagged three added restrictions.

## Evidence and suspected cause

See benchmarks/interpretation.md and scored answers 43466, fef44 and ac60f. One check narrowed earlier applications to those just before the cutoff. The model may have turned test examples or defaults into binding rules. A single AI reviewer assessed six repeated tasks. Allowing notice details as immediate questions reversed the overall ranking.

## Suggested improvement

Distinguish an example from a rule and a conventional default from user intent. Try fresh tasks and a second independent rating before changing the shared guide.

## Review and verification

Pending independent review of these three judgments and when to request details.
