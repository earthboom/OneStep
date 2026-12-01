---
id: K-PLAN-MOONSHOT
title: Use Moonshot exploration to challenge a costly design assumption
summary: Give independent reviewers the same evidence and ask which existing structure the outcome actually requires. Test each alternative against its consumers, exceptions and operating conditions before planning implementation.
kind: method
scope: AI-assisted planning for recurring or expensive technical design problems with inspectable evidence
keywords: [Moonshot, blind exploration, design assumptions, falsification, consumer contract, design fixation, parallel prototyping, 문샷, 문샷 탐색, 숨은 전제, 구조적 대안, 반증, 독립 탐색, 설계 고착]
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

**Choose a question someone can act on.** Identify the beneficiary, the recurring cost of the current approach and a concrete way to investigate it. Include keeping today's design among the options. For each proposal, write which dependency it changes and which caller would notice. Group suggestions that rely on the same mechanism even when different reviewers proposed them. A proposal to remove a dependency and another to keep it only for an exceptional caller make distinct predictions about that caller.

**Time the exchange of ideas.** Keep the first sketches independent and similar in detail. Then share the sketches, compare the assumptions behind them and let reviewers revise in light of a counterexample. One person can sketch alternatives before seeking feedback. Several AI sessions can inherit the same assumptions from the brief or training. Count distinct mechanisms and observations, and keep the strongest objection visible even when only one reviewer found it.

## Applicability and exceptions

Use this when existing proposals repeatedly tune the same structure or when a mistaken premise would be costly. A well-understood local fix can proceed directly. Worker count, model brands, tickets and workspace layout were choices made in the case. Blind exploration is useful only where independent proposals can affect the decision.

## Checks

For a proposed removal, name the observable behavior, find who relies on it, and record a counterexample that would require preserving it. For example, one effect that reads duration can justify carrying a timestamp for that effect without sending it for every effect. Record source findings, calculated savings and measured outcomes separately. [Choosing evidence for a risky design assumption](../code/K-CODE-DESIGN-VALIDATION-EVIDENCE.md)

Before committing to a candidate, write down the observation that would lead back to the baseline, the exception that would narrow the change and the evidence needed to proceed. Rank novelty and feasibility separately. Revisit the initial ranking with the actual result. [Choose the next experiment and its stopping criteria](K-PLAN-EXPERIMENT-DECISION.md)

## Evidence

The user-supplied report `moonshot_case_study.html` (2026-12-01, sections 01–05, SHA-256 `33615b5c054606b38e9d6f2c687f51bf25fb4e2bbbd191d3672795c66552dadf`) reports that human feedback shifted the HitBox investigation from retaining an empty component to checking whether consumers could use coordinates, values and tags directly. In a separate audit, 9 of 310 evaluated cues read duration. The report records four designs, implementation starts and planned measurements. It does not provide a matched post-change server tick measurement against the 33.3 ms budget.

In a OneStep planning catalog trial, caching translations by complete source row reduced translation input from nine rows to three across an addition, a display-title change and an archive. The fixed-reference Korean pages agreed at every step. Caching by stable ID alone would miss the title change. Human correction and end-to-end translation cost remain open. [Trial method, results and limitations](K-PLAN-EXPERIMENT-DECISION.md#checks)

### What outside evidence adds

- **Feedback timing.** Dow and colleagues gave 33 novice web-ad designers equal time and critique. Those who produced multiple drafts before receiving critique made more varied designs and better final ads by clicks and expert ratings. In Bernstein, Shore and Lazer's three-person route-finding experiment, intermittent sharing combined high average performance with frequent discovery of the optimum. These experiments motivate an independent first pass followed by exchange. Neither tested OneStep engineering teams or established an optimal number of agents. [Dow et al., experiment and results](https://hci.stanford.edu/publications/2010/parallel-prototyping/ParallelPrototyping2010-submitted.pdf) · [Bernstein et al., randomized comparison](https://pubmed.ncbi.nlm.nih.gov/30104371/)
- **AI convergence and execution.** Doshi and Hauser found that access to AI story ideas improved individual evaluations while making short stories more similar across writers. Si and colleagues found higher blind novelty ratings for AI-generated NLP research proposals and identified repeated ideas and weak self-evaluation. In their follow-up, 43 researchers executed assigned proposals. Ratings for AI ideas fell more from proposal to execution across all four measures. Keep the initial proposal, review and observed result together so that the original judgment can be checked. These results concern short fiction and NLP experiments. [Doshi & Hauser](https://arxiv.org/abs/2312.00506) · [Si et al., ideation](https://arxiv.org/abs/2409.04109) · [execution](https://arxiv.org/abs/2506.20803) · [authors' GitHub review data for both stages](https://github.com/NoviScl/AI-Researcher)
- **Selecting and recording a problem.** Hamming's Bellcore lecture pairs the importance of a question with having a plausible way to attack it. DARPA's Heilmeier questions make the beneficiary, cost, time and interim test explicit. Rust's public RFC template asks what happens if the project does nothing and calls for drawbacks, corner cases and unresolved questions. These are a researcher's judgment and two organizations' working practices. Use the questions that could change the decision. [Hamming, p. 6](https://edocs.nps.edu/AR/topic/misc/Hamming%20Lecture%20YouAndYourResearch.pdf#page=6) · [DARPA questionnaire](https://www.darpa.mil/about/heilmeier-catechism) · [Rust RFC template on GitHub](https://github.com/rust-lang/rfcs/blob/main/0000-template.md)
