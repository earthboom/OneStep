# Verify the cause of a failed review before repeating production

- Date: 2026-12-13
- OneStep version used: 31af9c94 with the local Scout and work lifecycle revision
- Relevant skills/instructions: vegabond-scout, agents/references/work-lifecycle.md, vegabond-review
- Kind: positive
- Status: received
- Task context: Three read-only Windows CLI sessions using gpt-6-sol and synthetic projects with empty stores.

## Expected and observed

Expanded work should check whether the plan can achieve the goal and whether individually correct parts work together. A local review should retain its direct procedure. The AI inspected completed command outputs and final answers in one session per case.

| Case | Evidence from the run |
| --- | --- |
| Plan only | The draft used invitations as success. The answer required unaided completion by 120 staff and calculated 40 hours for 15 minutes of coaching and 5 minutes of assessment per person. It deferred rollout under a 20-hour limit and proposed alternatives without executing them. |
| Release review | Both component tests passed in the scenario. The answer traced a $12 refund to a $1,200 display, called for correcting the shared unit contract and implementation, and withheld release pending an unavailable end-to-end replay including exactly-once delivery. |
| Local player review | The current contract preceded the probe. The unit test passed. Repeated stop delayed the restart from 110 to 113. The trace also showed a cleared pending request and a new deadline of 135 after playback resumed. |

## Evidence and limits

The full lifecycle appeared once in each expanded trace and zero times in the local trace. All three project snapshots were unchanged. Scout went from 613 to 606 whitespace-separated words. This measures document size only. These cases cannot establish improvement over the previous revision, reviewer independence, or reliable enforcement.

## Suggested follow-up

Repeat matched trials with changed constraints and previously unseen defects. Include a case where a valid design was implemented incorrectly and one where an upstream change invalidates a previously passing downstream check. Score correction of the cause, evidence for each required outcome and appropriate reuse of unaffected checks.

## 2026-12-13 requirement coverage

The [lifecycle](../agents/references/work-lifecycle.md) now links each independent obligation to its expected outcome, relevant decisions, delivered revision and observed result. The optional [file check](../agents/references/checking-evidence.md) compares a separate definition and result set. It cannot detect an omitted requirement outside those definitions or prove execution.

Four new read-only CLI sessions, one per case, left their project snapshots unchanged. The first three repeated the tasks above. The plan identified the 40 vs 20 hour conflict. The integration review called for changing the unit conversion and withheld release pending replay. The local probe showed a delay from 110 to 115, cancellation and a new fade ending at 121. Only the three expanded sessions printed the full lifecycle. None printed the optional file-check guide.

In the fourth case QA claimed that the v3 payment release passed. The answer withheld release and distinguished all four outcomes.

| Requirement | Observation | Decision |
| --- | --- | --- |
| R1 amount | v2 display passed before the formatter changed | Open pending v3 replay |
| R2 retry | Two credits for the same event in v3 | Failed, repair and rerun |
| R3 merchant | Acme shown on the v3 receipt | Passed |
| R4 printing | App-only deployment, no kiosk | Not applicable |

The replay environment was offline. The prior failure remains a failure. These are manual observations from synthetic projects, with no estimate of how frequently they will repeat. A separate test of the packaged helper on the documented example passed both rows, then reopened only the amount row after a change to the app. K-CODE-ACTIVE-DESIGN-REVIEW, K-CODE-AI-CHANGE-QUALITY and K-CODE-CHANGE-TESTS informed the boundary and preservation cases. K-CODE-AGENT-INSTRUCTION-AUDIT, R-CODE-AGENT-BRIEF-ORDER and R-CODE-UE-EVIDENCE-PROXY informed checking actual outputs against independent expectations. Host-specific mechanisms and engine timing were excluded.

## 2026-12-13 failure recovery

On the same checkout with the local recovery changes, changing design D used to reopen D alone. Refreshing only D then accepted old implementation A and integration I results. In the rebuilt project ZIP the same probe reopened D → A → I, kept independent U valid and still required A and I after D was refreshed. Updating the remaining fingerprints restored completion. The [CLI tests](../tools/test_check_evidence.py) also cover reopening a sibling when I identifies D as the cause, conflicting diagnoses, repeated corrections, faulty checks, invalid dependencies and identical files across revisions.

Five synthetic read-only sessions each ran once. We checked command output, final answers and unchanged inputs. Four expanded reviews read the lifecycle and withheld release. Each kept independent receipt and ledger evidence.

| Decision | Evidence |
| --- | --- |
| Design | Raw cents specified and implemented. Return to D, then A and I. |
| Implementation | D required conversion, A skipped it. Repair A and replay I. |
| Verification | Correct $12 display, obsolete $1200 expectation. Correct the step 2 check and try it on the unchanged product. |
| Uncertain | After two unsuccessful fixes, capture missing inputs and trace the first divergence. The offline replay left the observed failure open. |
| Preserve local review | No full lifecycle read. The existing test passed but the probe showed a restart delay from 110 to 114. |

K-CODE-DEPENDENCY-DIRECTION informed direct prerequisites. K-CODE-AI-CHANGE-QUALITY informed the baseline and independent control. K-CODE-ACTIVE-DESIGN-REVIEW and R-CODE-UE-EVIDENCE-PROXY informed separating plausible causes with an independent expectation. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed inspection of actual traces. Engine and host specifics were excluded.

The trials measured review decisions. They do not establish actual repair, consistent performance over repeated runs or compliance in other hosts. In particular, the design and implementation replies did not explicitly name a nearby successful example. Test that step during future repair trials. The file checker relies on declared dependencies, diagnoses and revisions.
