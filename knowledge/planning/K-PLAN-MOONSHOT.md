---
id: K-PLAN-MOONSHOT
title: Use Moonshot exploration to challenge a costly design assumption
summary: Give independent reviewers the same evidence and ask which existing structure the outcome actually requires. Test each alternative against its consumers, exceptions and operating conditions before planning implementation.
kind: method
scope: AI-assisted planning for recurring or expensive technical design problems with inspectable evidence
keywords: [Moonshot, blind exploration, design assumptions, falsification, consumer contract, 문샷, 문샷 탐색, 숨은 전제, 구조적 대안, 반증, 독립 탐색]
status: active
checked_at: 2026-12-01
---

# Use Moonshot exploration to challenge a costly design assumption

## Guidance

In the supplied case study, *Moonshot* names a way to discover structural alternatives. Its question is “If this object or step disappeared, which outcomes would its consumers still need?” Consider the common path and the exceptions separately.

1. **Prepare the evidence (Gate 2).** Give reviewers the goal, baseline, workload, operating constraints and exact locations of relevant observations. Label assumptions so reviewers can challenge them.
2. **Explore independently (Gate 3).** Share the same brief while withholding the lead's preferred answer and other reviewers' proposals. The case asked each worker for two hidden assumptions, one unconventional alternative and an observation that would disprove it.
3. **Try to disprove each claim (Gate 4).** Trace what consumers actually read or do. Look for the caller, lifecycle transition or operating condition that would break the alternative. Independent agreement can prioritize a check. Adopt only the parts supported by the evidence.
4. **Decide and carry the evidence forward.** Let the operator judge tradeoffs such as per-process speed versus hosts' total capacity. Give each accepted change an implementation check and a measurement under representative load. If human feedback exposes a recurring blind spot, retain the question that exposed it.

## Applicability and exceptions

Use this when existing proposals repeatedly tune the same structure or when a mistaken premise would be costly. A well-understood local fix can proceed directly. Worker count, model brands, tickets and workspace layout were choices made in the case. Blind exploration is useful only where independent proposals can affect the decision.

## Checks

For a proposed removal, name the observable behavior, find who relies on it, and record a counterexample that would require preserving it. For example, one effect that reads duration can justify carrying a timestamp for that effect without sending it for every effect. Record source findings, calculated savings and measured outcomes separately. [Choosing evidence for a risky design assumption](../code/K-CODE-DESIGN-VALIDATION-EVIDENCE.md)

## Evidence

The user-supplied report `moonshot_case_study.html` (2026-12-01, sections 01–05, SHA-256 `33615b5c054606b38e9d6f2c687f51bf25fb4e2bbbd191d3672795c66552dadf`) reports that human feedback shifted the HitBox investigation from retaining an empty component to checking whether consumers could use coordinates, values and tags directly. In a separate audit, 9 of 310 evaluated cues read duration. The report records four designs, implementation starts and planned measurements. It does not provide a matched post-change server tick measurement against the 33.3 ms budget.

For a possible OneStep trial, compare translation work for one changed catalog entry while checking the full reader-visible index after an addition, rename and archive. This is a proposed application. Its cost and correctness still need measurement.
