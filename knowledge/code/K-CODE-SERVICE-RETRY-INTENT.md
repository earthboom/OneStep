---
id: "K-CODE-SERVICE-RETRY-INTENT"
title: "Retry an operation after an ambiguous timeout"
summary: "A timeout leaves the outcome uncertain. Reuse an intent key only for a retry of the same action and respect the service's scope and retention window."
kind: "reference"
scope: "Retryable service operations. Provider-specific deduplication scope."
keywords: ["idempotency key","client token","retries","backoff","jitter","timeout","deduplication","멱등성","재시도","중복 요청","응답 유실"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-MATCH-RESULT-SETTLEMENT"]}
---

# Retry an operation after an ambiguous timeout

## Guidance

A timeout leaves the outcome uncertain. Reuse an intent key only for a retry of the same action and respect the service's scope and retention window.

Define one key per logical operation, its caller scope, payload equivalence and replay result. Couple deduplication to the durable change or design reconciliation for the gap. Reject reuse with different intent. Give retries a total deadline and one coordinator. Cap increasing delays and add jitter to spread simultaneous retries.

## Applicability and exceptions

EC2 client tokens illustrate one service contract. Other providers can scope or expire keys differently. After expiry query the outcome before reissuing an irreversible action. A new intentional action can have identical parameters.

## Checks

Drop a response after commit, retry concurrently, change one argument with the old key and then issue a new key. Count durable effects and acknowledgements separately. Test beyond retention.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [AWS EC2 - client tokens and idempotency scope](https://docs.aws.amazon.com/ec2/latest/devguide/ec2-api-idempotency.html)
- [AWS Builders Library - timeouts, retries and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)

See also [K-CODE-MATCH-RESULT-SETTLEMENT](K-CODE-MATCH-RESULT-SETTLEMENT.md).
