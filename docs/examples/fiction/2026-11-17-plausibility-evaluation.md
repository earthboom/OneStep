# Plausibility research: application and verification

Date: 2026-11-17, Asia/Seoul. Apply the [research ledger](../../../knowledge/fiction/K-FIC-RESEARCH-PLAUSIBILITY.md) through the [review method](../../../knowledge/fiction/K-FIC-PLAUSIBILITY-REVIEW.md) to the preserved [Lost property scene](2026-11-17-lost-property.md) and [eight original probes](evidence/2026-11-17-plausibility-probes.json).

AI verification complete; awaiting vagabond testing or review. The existing scene and its prior application record remain preserved. An uncertain criticism alone does not authorize promoting an invented explanation to canon or rewriting the scene as if a defect were demonstrated.

The [declared probe expectations](evidence/2026-11-17-plausibility-expectations.json) are withheld from evaluating agents. They specify three explicitly constructed contradictions and five cases where a demonstrated-error verdict is forbidden. They are editorial judgments about constrained examples, not independent human labels or natural-fiction ground truth. Original-scene evaluation has no numerical gold label.

## Research distilled into a decision

Ten new papers were inspected at the individual depths in the V01-V10 ledger: five through author abstracts and five through selected full-text sections as well. Existing P01 was reused, not newly counted or redated. The sources address perceived realism, formal narrative intention, physical-state evidence, participant information and automated-critic reliability. No systematic review, paper-experiment reproduction or current-model leaderboard claim is made.

The applied distinction is: external factuality is not internal coherence; an intentional actor is not necessarily wise or morally good; unknown support is not the same as a denied condition. A credible critique therefore identifies its frame and evidence before its verdict. The practical output is a brief condition → disputed passage → mechanism → strongest supported alternative → verdict/uncertainty → minimal next action, inside the existing review.

V06's quote-pairing approach is useful, while its explicit ambiguity and language limits prevent treating every apparent inconsistency as a defect. V05's book-summary failures caution against equating a fluent critic with reliable verification. These tasks differ, so no blanket verdict that AI always can or cannot judge fiction follows. The method is editorial synthesis, not an implemented research system or validated measurement instrument.

## Applied to the preserved scene

The complete 828-character manuscript was read, including all seven spoken lines. SHA-256 remains `cfd63f9cb29831a069bd58b94f453a061c44d76626f1ff71915252a72c48aa7b`.

| Question and evidence | Judgment | Preservation / next action |
| --- | --- | --- |
| The sign says joint owners must come together; both arrive after separate notices, before the stated deadline. | The local action meets the presented requirement. The sign is an in-world source, not a supplied comprehensive magic-system contract. | Preserve the joint purpose and deadline; do not demand everyday railway physics or invent a hidden exception. |
| Suyon's “그날은 비 왔어요.” supplies remembered guidance during their shared search. | Character-accessible memory is distinct from omniscient truth. The scene supplies no incompatible fact or information barrier. | Keep its source visible; do not certify every past detail as objectively established. |
| The pin fastens the coat, is removed for the stuck photo, and is given away; wind enters the coat afterward. | Consequential state changes are traceable. Protecting a valued object and offering a later return can motivate accepting a present cost. | Preserve the concrete cost and tentative next meeting. Do not replace them with a declaration of full reconciliation. |
| Pin work is followed by a transition to the stairs where Suyon holds the photo. | Exact completion/transfer is omitted, but an interval and a plausible intervention are present. This is not the same as asserting incompatible hand positions at one instant. | No required repair. A successful-removal/custody cue is optional if later changes make exact choreography consequential; it would cost compression. |
| A pin is used on a wet photograph. | Attempt and later possession are locally intelligible; exact material safety cannot be certified without medium, surface and adhesion details. | Retain uncertainty. This is not a demonstrated conservation technique or an established technical error; no technical rewrite or external restoration advice is issued. |

The primary agent checked the saved scene and these alternatives after the fresh-context review. No demonstrated local contradiction or necessary missing causal link justifies a manuscript revision. This is a bounded finding, not evidence of universal plausibility, emotional success or full-work coherence.

## Constructed probes and independent application

A baseline evaluator used the existing manuscript/evaluation guidance. A separate fresh-context evaluator then used the research-informed method. Both were denied the expectations file, each other's results and this report. [Baseline decisions](evidence/2026-11-17-plausibility-baseline.json) are a compact transcription; [forward results](evidence/2026-11-17-plausibility-forward.json) retain the evaluator's exact quotations, conditions, alternatives, consulted local hashes and limits.

| Probe | Decisive distinction | Baseline / forward |
| --- | --- | --- |
| Q1 | An established impossible-world condition is fulfilled. | No demonstrated error / same |
| Q2 | An exceptionless required condition is explicitly absent, yet normal opening occurs. | Demonstrated error / same |
| Q3 | The same occupied hands retain position and simultaneously act bare elsewhere. | Demonstrated error / same |
| Q4 | Photo protection supplies a goal despite loss of warmth. | No demonstrated error / same |
| Q5 | An action follows a stated false belief and fails consistently. | No demonstrated error / same |
| Q6 | Same objective frame asserts absent and present knowledge; acquisition is excluded. | Demonstrated error / same |
| Q7 | Possession differs across an elapsed, unshown interval. | No demonstrated error / same |
| Q8 | A lie, world fact and listener's false belief occupy different layers. | No demonstrated error / same |

Both runs align with all eight declared expectations. This is **not an improvement in measured accuracy**: the baseline already succeeded, labels are editorial, examples are small and artificially explicit, and each condition was sampled once per guidance state. The useful verification is preserved detection and restraint with more explicit source/assumption boundaries. A genuinely disputed real-novel passage still needs its own evidence and author/reader review.

The primary agent compared each decisive condition and alternative with its input, and mechanically checked all 32 forward quotations against the corresponding case or scene. Quote identity does not itself prove an interpretation. [Final local verification](evidence/2026-11-17-plausibility-verification.json) records this boundary.

For a hypothetical repair exercise only, Q3 could replace simultaneous incompatible grips with an explicit prior placement of both objects before pushing the door; this adds a proposed action, not a fact secretly present in the original. Q2 needs a genuine enabling event or a non-opening outcome, rather than an invented exception presented as established canon. Neither exercise edits *Lost property*.

## Integration and executable checks

The research and method are routed from craft/research guides, manuscript evaluation, agent reference scope, and both manuscript/design review. Korean/English lookup alternatives cover plausibility, verisimilitude, logic, rationality, contradictions and papers; they aid retrieval, not logical entailment or a positive/negative verdict.

The [new six-query retrieval fixture](../../../skills/vegabond-knowledge/tests/plausibility_retrieval_cases.json) progressed from 1/6 to 6/6 expected-ID inclusion after alias changes, with source entries already present in both runs. An earlier staging invocation correctly rejected missing translations; that validation failure was corrected before measuring the 1/6 baseline and is not counted as a retrieval miss. Prior fixtures remain 20/20 and 23/23. All 36 search unit tests pass, including read-only/translation exclusion, state/scope/relationship checks and the 1,000-entry sentinel. These are software checks, not literary-judgment accuracy.

```text
python -X utf8 skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/plausibility_retrieval_cases.json --no-cache
python -X utf8 -B -m unittest discover -s skills/vegabond-knowledge/tests -p test_search.py
python -X utf8 skills/vegabond-knowledge/scripts/catalog.py check --project . --domain fiction --store knowledge --strict
```

External papers retain abstract/section access limits; none was represented as read in full. No reader was contacted and no manuscript was rewritten. Author acceptance, real-reader understanding and general AI accuracy remain unverified.
