---
id: K-CODE-MATCH-RESULT-SETTLEMENT
title: Verify completion after a partial match settlement
summary: Distinguish receipt of a match result from durable completion of its required steps. Follow a repeated request through the caller response and the reloaded account.
kind: method
scope: Services that apply multiple persistent changes for one match outcome
keywords: [match settlement, match result, partial failure, idempotency, retry, duplicate delivery, durable completion, 정산, 부분 실패, 재시도]
status: active
checked_at: '2026-12-01'
---

# Verify completion after a partial match settlement

## Guidance

For each consequence, identify its owner, durable write and acknowledgement. Trace what the caller receives if an intermediate step stops. An idempotency key identifies the same intent across retries. Check which outcome the key records, when it is recorded, and how its lifetime compares with delayed delivery.

## Applicability and exceptions

A receipt may legitimately acknowledge queued work. In that contract, identify the separate completion signal and the mechanism that resumes unfinished work. Optional statistics and required player possessions may have different failure policies.

## Checks

Use a disposable account. Compare a normal result with failure before persistence, failure after the first durable write, and a lost acknowledgement after completion. Repeat the same intent and reload account state. Check each required consequence once and verify that the reply accurately describes the state.

## Evidence

AWS explains the relationship between recording intent and mutating state, including late requests. Splitting the checks by settlement step is a domain application. No account loss, duplicate award or recovery outcome is asserted here. [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)