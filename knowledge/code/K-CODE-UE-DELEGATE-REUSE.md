---
id: "K-CODE-UE-DELEGATE-REUSE"
title: "Choose a delegate binding and release it at the right boundary"
summary: "Use multicast for independent observers. End subscriptions when the association ends, even when both objects remain alive."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["multicast delegate","AddUObject","AddWeakLambda","RemoveAll","Broadcast","Observer","재구독","중복 호출","위젯 재사용","델리게이트"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-UMG-BINDING-FRAME-COST"]}
---

# Choose a delegate binding and release it at the right boundary

## Guidance

Use multicast for independent observers. End subscriptions when the association ends, even when both objects remain alive.

Broadcast does not specify listener order. Finish authoritative changes before notifying. AddUObject tracks a UObject target weakly. AddWeakLambda guards its associated object, so review every additional capture. Keep the subscription identity and publisher together. On rebinding, remove the old binding before subscribing to the new publisher, then render its current snapshot.

## Applicability and exceptions

RemoveAll only matches bindings associated with that object. It can miss unassociated lambdas and remove unrelated bindings for the same target. Use an explicit call for ordered work that needs a return value.

## Checks

Show A twice, switch to B, update A and B, then hide and reopen. Assert one current update, zero stale updates and identical gameplay with no view.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Multicast Delegates - binding and broadcasting](https://dev.epicgames.com/documentation/en-us/unreal-engine/multicast-delegates-in-unreal-engine)
- [Epic Actor Lifecycle - EndPlay](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-actor-lifecycle)

See also [K-CODE-UE-UMG-BINDING-FRAME-COST](K-CODE-UE-UMG-BINDING-FRAME-COST.md).
