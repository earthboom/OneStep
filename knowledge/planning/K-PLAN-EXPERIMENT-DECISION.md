---
id: K-PLAN-EXPERIMENT-DECISION
title: Choose the next experiment and set stopping criteria
summary: Test an uncertainty whose resolution could change the next commitment. Agree on the comparison, cost limit and actions for a favorable, adverse or inconclusive result before collecting evidence.
kind: method
scope: Exploratory planning when several courses of action are open and another test consumes time or money
keywords: [value of information, experiment selection, stopping criteria, kill criteria, technical spike, feasibility test, 정보가치, 실험 선택, 중단 기준, 가설 검증, 기술 스파이크, 판별 실험]
status: active
checked_at: 2026-12-01
---

# Choose the next experiment and set stopping criteria

## Guidance

1. Write down the decision due next and what you would do today. List the assumption that could reverse that choice. For competing explanations, describe an observation they predict differently. A demo that looks successful under both explanations leaves the choice open.
2. Pick the least costly observation that faithfully exercises that difference. Often this is a caller trace, an interview about a recent decision or a comparison against the existing process. Include setup, waiting and interpretation in the cost. An expensive test can be worthwhile when it can avert a larger irreversible commitment. If every plausible result leads to the same action, look for another question.
3. Before the test, identify the baseline, the condition that makes the comparison fair, the budget or time limit, who will decide and what happens on each outcome. Use a numerical threshold when a real constraint supplies one. For noisy evidence, state what would make the result inconclusive. If the test reaches its limit, record the uncertainty and decide whether a better test is worth its cost.
4. Separate technical feasibility, operating cost and the benefit to the intended user. Passing one can justify testing the next. Keep the evidence and the reason for stopping or narrowing the idea so later teams can see what would warrant reopening it. [Outcome indicators](K-PLAN-OUTCOME-INDICATOR.md) · [Choosing technical validation evidence](../code/K-CODE-DESIGN-VALIDATION-EVIDENCE.md)

## Applicability and exceptions

Use this after [Moonshot exploration](K-PLAN-MOONSHOT.md) or whenever a team must decide whether to fund another investigation. A simple reversible change can be cheaper to implement and observe directly. If the prototype omits the interaction that determines success, increase its fidelity or narrow the claim. Treat a broken instrument or an unrepresentative workload as an inconclusive test. A faithful counterexample can still rule out a universal claim even if it occurs rarely.

## Checks

**Worked proposal for OneStep.** Suppose the decision is whether to translate only changed catalog rows. Compare the current full translation and the candidate on the same starting catalog and the same addition, rename and archive. Capture the complete reader-visible index for each operation. Check that surviving rows stay paired with the right detail, stale rows disappear, links resolve and preserved text still conveys the source. Count the work required for translation and human correction over the same three operations.

| Observation | Decision it would support |
| --- | --- |
| All three views agree in meaning and links, with less total work | Extend the trial to another catalog before a wider change. |
| An archived or renamed entry keeps a stale link | Reject that version for the affected operation. Preserve the full path there and test a narrower alternative if worthwhile. |
| Output is equivalent, but setup and correction consume the saving | Keep the baseline at this workload. Reopen if the workload changes enough to alter the cost comparison. |
| The baseline translation is disputed or the work counts are incomplete | Resolve the reference or the measurement before comparing efficiency. |

**Trial result, 2026-12-01.** We ran the catalog builder and checker on a temporary copy of three planning entries' metadata. Starting with two entries, we added the third, renamed its display title under the same ID, then archived it. Both methods used an identical fixed Korean reference for the fields and rebuilt the reader's tables from current membership. The baseline translated every row. The candidate reused a translation only when the complete English row matched. Initialization cost both methods two rows.

| Change | Full rows / source characters | Changed rows / source characters |
| --- | ---: | ---: |
| Add the third entry | 3 / 1,834 | 1 / 635 |
| Rename its display title | 3 / 1,815 | 1 / 616 |
| Archive it (active and archive views together) | 3 / 1,819 | 1 / 620 |
| Total after initialization | 9 / 5,468 | 3 / 1,871 |

Both methods produced identical Korean fixture pages at each step. We checked membership, link targets and file existence, the new title and archive status. Reusing the old row by ID alone would have left the old title visible. The counts measure input to row translation, including Markdown and keywords. The fixture uses a fixed page layout and empty detail targets. It does not measure translation quality, human correction, tokens, elapsed translation time or the cost of maintaining a persistent cache. The result supports testing those costs on another catalog before changing the translation procedure. Replay script (`docs/examples/planning/catalog-translation-trial/replay.py`) · Measured counts and full rendered fixture pages (`docs/examples/planning/catalog-translation-trial/results.json`) · [Original cost report](../../feedback/2026-11-25-full-catalog-retranslation-cost.md)

## Evidence

- **Decision theory and a field test.** Howard's information-value theory connects the usefulness of information to the consequences and probabilities of available decisions. The qualitative cost comparison above is a practical adaptation. In four randomized entrepreneurship trials with 759 firms, Camuffo and colleagues studied training in hypothesis-driven decision making. The three new trials detected increased termination of ideas. The result concerns that training and population. It supplies no universal target rate for stopping technical projects. [Howard, IEEE](https://doi.org/10.1109/TSSC.1966.300074) · [Camuffo et al., published replication](https://doi.org/10.1002/smj.3580) · [authors' working paper](https://cepr.org/publications/dp15972)
- **A decision that changed over time.** In his 2016 TED talk, Astro Teller describes ending a cargo-airship project because obtaining the first decisive data would cost about $200 million. His account of Loon in that talk was an interim view. X later documented service in Kenya and the project's 2021 closure because the path to commercial viability was longer and riskier than expected. Ask separately what worked technically and what the organization could sustain. Both sources come from the organization involved. [TED talk](https://www.ted.com/talks/astro_teller_the_unexpected_benefit_of_celebrating_failure) · [official YouTube recording](https://www.youtube.com/watch?v=2t13Rq4oc7A) · [X's Loon retrospective](https://www.x.company/projects/loon/)
- **Practitioner objections.** In an r/agile discussion, the author describes investigations that made subsequent estimates look smaller while consuming a sprint themselves. Replies describe cases where investigation changed the approach or priority. An r/gamedev contributor describes the opposite problem, a prototype too thin to judge how a game feels. These are firsthand concerns for choosing what to count and what the prototype must preserve. They offer no comparison of how often either failure occurs. [r/agile discussion](https://www.reddit.com/r/agile/comments/1o6rc6j/i_dont_get_spikes/) · [r/gamedev discussion](https://www.reddit.com/r/gamedev/comments/1cx5kio/)
