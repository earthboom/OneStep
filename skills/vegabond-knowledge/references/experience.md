# Decisions, preferences and regression evidence

Update the owning style guide, canon or decision record first. Link to it when another entry needs the decision. Use existing [storage fields](storage.md). Keep private drafts and personal history in their project.

| Evidence | Where it belongs | What to preserve |
| --- | --- | --- |
| Explicit decision | Local owner or scoped knowledge convention | Source, date, chosen alternative, reason if given, affected callers and exceptions |
| Confirmed preference | Author's local style guide | Accepted example, relevant contrast, context and limits. A single edit does not establish a general preference. |
| Inference or suggestion | Keep tentative. Save a hypothesis only if follow-up matters and is authorized. | Disconfirming example and evidence still needed |
| Reproduced failure | Project record | Trigger, symptom, cause confidence, correction and regression below |

## Connect a failure to a test

In the existing Recheck and prevention section, link a stable test or manual trace. Give its prerequisites, smallest failing input, expected observable output, preserved state and a nearby case where the rule must not apply. Identify the checked revision and environment. Mark proposed prevention separately from independently verified prevention. If a contract changes, re-evaluate the trigger before reusing the test.

For example, when a repeated stop must preserve a deadline, observe a fresh restart at the original endpoint and separately try cancellation of an already queued start. A contract that renews the deadline requires different expectations. A retrieval test alone cannot establish runtime prevention.
