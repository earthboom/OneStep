# Feedback on multi-query search output in short previews

- Date: 2026-12-15
- OneStep version used: 1d217a8, 562 entries
- Relevant skills/instructions: vegabond-knowledge, skills/vegabond-knowledge/scripts/search.py, agents/vegabond-agent.md
- Kind: problem
- Status: reviewing
- Task context: Read-only rendering research in a linked game project.

## Expected and observed

A 2 KB tool preview cut off the first of four paired searches. The original 57.6 KB brief put nine unbound source descriptions ahead of later results.

## Evidence and suspected cause

The candidate view now groups unchecked sources by state. The full brief remains available for source IDs. A [controlled replay](../benchmarks/results/2026-12-15-candidate-output.json) with four rendering queries and a limit of six retained 25 primary hits across eight pages. Output fell from 41,638 to 16,576 bytes. These are comparable queries. The original four strings were not recorded.

## Suggested improvement

The remaining issue is seeing later queries when a host truncates the entire response. In a short preview, query one topic at a time. Keep warnings, source details on demand and access to the original documents.

## Review and verification

The single-topic correction is covered by `test_lookup_contract.py`. Keep the batch issue open because all four queries still exceed the preview budget.
