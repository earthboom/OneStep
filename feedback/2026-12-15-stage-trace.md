# Check stage decisions against the same acceptance cases

- Date: 2026-12-15
- OneStep version used: 1d217a81 with local stage trace and execution tracing changes
- Relevant skills/instructions: vegabond-scout, vegabond-revise, vegabond-code, vegabond-review, agents/references/work-lifecycle.md
- Kind: suggestion
- Status: received
- Task context: Maintaining an inclusive membership threshold from planning to execution

## Expected and observed

The existing brief already required IDs. A matching ID alone leaves room for a plan omission, changed design boundary or implementation limited to examples. The optional stage checker compares the full set, decision and outcomes, binds upstream files and repeats the check with rotated inputs. The packaged two-condition example passed both executions. The surrounding checkout had unrelated changes, so the example cannot certify the whole checkout.

## Evidence and suspected cause

See tools/test_stage_trace.py and agents/references/stage-trace.md. Negative controls include a day-32 omission, a fixed output, an uncalled handler and a stale downstream decision. Expanded checks exposed Python 3.14 branch metadata and first-call observation gaps. The related 164 tests passed after correction, as did nine portable tests.

K-CODE-ACTIVE-DESIGN-REVIEW, K-CODE-DESIGN-DELIVERY-SCOPE and K-CODE-DESIGN-VALIDATION-EVIDENCE informed the boundary and consumer checks. R-CODE-UE-EVIDENCE-PROXY and R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed independent replay and source inspection. No engine or unrelated authentication behavior was assumed.

## Suggested improvement

Independently assess whether an implementer can reconstruct the full range from a plan and design alone. Function entry and correct output cannot prove that a return value was consumed.

## Review and verification

Pending independent review of transfer to free-form deliverables and compound rules.
