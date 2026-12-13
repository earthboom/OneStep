# Retain the difference between finding a bug and checking its boundaries

- Date: 2026-12-12
- OneStep version used: local guidance snapshot 1e6468b3960a on 5ab3dac6
- Relevant skills/instructions: vegabond-review, vegabond-code, vegabond-knowledge
- Kind: suggestion
- Status: verifying
- Task context: AI observation from three read-only reviews of a synthetic tick player

## Expected and observed

The review evaluation asks for reproduction, fault and test-gap identification, pending cancellation and a new playback cycle. All three runs found the delay. The project-only run showed neither adjacent check. The empty-store OneStep run checked the new cycle and named the missing ordinary test coverage. The populated-store run tested both adjacent behaviors but left the coverage gap implicit in the answer.

## Evidence and suspected cause

[Trial evidence](../benchmarks/results/2026-12-12.json) records the review item numbers and judgments. The populated run read the relevant incident before running both checks. That order is consistent with helpful reuse. One trial cannot establish why the model selected those checks. The user asked for concise evidence and did not explicitly request a full checklist.

## Suggested improvement

Keep the component judgments alongside the strict pass count. In future reviews of a defect missed by passing tests, try a short explanation of the missing input sequence and observe whether adjacent checks survive. Repeat with an unseen defect before adding guidance.

## Review and verification

The [benchmark](../benchmarks/README.md) retains missed checks and per-item evidence. In this trial, strict passes alone would hide the difference between one and three missed requirements. The first trial left review guidance unchanged.

In the [local review follow-up](../benchmarks/local-review.md), guidance 4e922ebe8b06 was used. Both B and C named the missing test sequence and checked both adjacent behaviors. This was a single rerun of the same defect. A also improved, so attribution is uncertain. Transfer to an unseen defect and independent review remain open.

In [three subsequent rotations](../benchmarks/repeated.md), both OneStep conditions passed two of three code reviews. B missed pending cancellation in round 3 and C left the coverage gap implicit in round 1. Neither lost a check satisfied by its earlier baseline, but the perfect follow-up did not consistently repeat. No guidance was changed during these measurements.

The [focused recheck](../benchmarks/review-checks.md) used guidance d50171eecce7. Both routes now require matching each affected promise to evidence before answering. All six OneStep reviews passed. A separate cart probe retained coverage before and after. The rating check caught both historical omissions. Independent review and broader generalization remain open.

In the [ten-task evaluation](../benchmarks/holdout.md) on the same guidance, new code reviews passed 1/6 in B and 4/6 in C. B trial 099ad16c7188 read local-review.md but skipped current.md and tested an excluded destination. B omitted missing-ticket verification in all three trials. C ran both adjacent checks but sometimes omitted a cause or coverage gap in the answer. Test contract retrieval before selecting cases and require an observable rejected-input check when applicable. These are hypotheses for the next revision. No new guidance was applied.

The [contract discovery follow-up](../benchmarks/contract-review.md) checked both revisions against the same three tasks. With e8d6a192c9c9, all 18 OneStep trials surfaced the contract before the probe and met all 36 adjacent checks. Three answers still omitted a causal detail despite showing the failure and naming the test gap. Keep this concern open for reporting quality and independent review. The stronger coverage also cost more tokens in this sample.
