---
id: "K-CODE-STATE-MACHINE-REENTRANCY"
title: "Serialize nested transitions and reject stale timers"
summary: "Give transitions an ordering policy. Distinguish duplicate delivery from a valid return to the same state."
kind: "reference"
scope: "Event-driven state machines. SCXML as a reference and UE 5.9 delegates as an example."
keywords: ["state machine","FSM","run-to-completion","transition guard","reentrancy","macrostep","상태 머신","재진입","중복 전환","타이머"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-DATA-INVARIANTS"]}
---

# Serialize nested transitions and reject stale timers

## Guidance

Give transitions an ordering policy. Distinguish duplicate delivery from a valid return to the same state.

Run-to-completion handles an external event and its internal follow-ups before the next external event. Check phase and attempt, commit the next snapshot, then publish. Queue nested external requests until publication completes. Capture the attempt on delayed callbacks. Define priority if timeout and success coincide.

## Applicability and exceptions

This adapts SCXML semantics. A cycle of unconditional internal transitions can prevent progress.

## Checks

Enter A, B, A. Fire the first A timer during the second A. Expect no change. Let a listener request C while another reads B. Both should see committed B before C.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [W3C SCXML - interpretation algorithm and macrosteps](https://www.w3.org/TR/scxml/)
- [Epic Multicast Delegates - binding and broadcasting](https://dev.epicgames.com/documentation/en-us/unreal-engine/multicast-delegates-in-unreal-engine)

See also [K-CODE-DATA-INVARIANTS](K-CODE-DATA-INVARIANTS.md).
