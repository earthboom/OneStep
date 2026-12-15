---
id: "K-CODE-UE-FRAMEWORK-FIELD-GUIDE"
title: "Review Unreal gameplay architecture through one end-to-end change"
summary: "Trace one operation from input to cleanup. Follow the decision links below to study lifetime, authority, failure and cost together."
kind: "method"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["Unreal Engine","UE5","gameplay framework","architecture","learning roadmap","Unreal C++","설계 원칙","언리얼","게임 프레임워크","아키텍처","기반 구조","학습 로드맵"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-CPP-GAMEPLAY-FRAMEWORK","K-CODE-PRINCIPLE-REUSE"]}
---

# Review Unreal gameplay architecture through one end-to-end change

## Guidance

Trace one operation from input to cleanup. Follow the decision links below to study lifetime, authority, failure and cost together.

Exercise a timed movement bonus that can be refused, refreshed and carried across a Pawn replacement only when rules allow. Draw three views: the object lifetime timeline, the request and notification sequence, and the compile-time dependency graph. Label each value with writer, readers, invariant and reset event. Mark every asynchronous handoff and point where cancellation is still possible.

### Architecture and C++

- [Protect common lifecycle work while allowing feature policies](K-CODE-CPP-LIFECYCLE-EXTENSION.md)
- [Keep identity across vector growth and erase](K-CODE-CPP-VECTOR-BORROW-INVALIDATION.md)
- [Classify Unreal module dependencies at the public header](K-CODE-UE-MODULE-DEPENDENCY-VISIBILITY.md)
- [Replace a framework service while preserving caller behavior](K-CODE-REFACTOR-BRANCH-BY-ABSTRACTION.md)

Related reading includes [API-CONTRACTS](K-CODE-API-CONTRACTS.md), [DEPENDENCY-DIRECTION](K-CODE-DEPENDENCY-DIRECTION.md), [CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.md).

### World and lifetime

- [Place gameplay state by writer, audience and reset point](K-CODE-UE-FRAMEWORK-STATE-SCOPE.md)
- [Diagnose a changed default on an existing instance](K-CODE-UE-CDO-DEFAULT-PROPAGATION.md)
- [Reject stale completion after travel or object reuse](K-CODE-UE-ASYNC-WORLD-READINESS.md)
- [Serialize nested transitions and reject stale timers](K-CODE-STATE-MACHINE-REENTRANCY.md)
- [Choose a delegate binding and release it at the right boundary](K-CODE-UE-DELEGATE-REUSE.md)
- [Publish worker results safely across world shutdown](K-CODE-UE-TASK-RESULT-LIFETIME.md)

Related reading includes [UE-LOADMAP-TEARDOWN-ORDER](K-CODE-UE-LOADMAP-TEARDOWN-ORDER.md), [UE-TIMER-MANAGER](K-CODE-UE-TIMER-MANAGER.md), [RESOURCE-OWNERSHIP](K-CODE-RESOURCE-OWNERSHIP.md).

### Network and services

- [Separate RPC routing from gameplay decisions](K-CODE-UE-RPC-OWNING-CONNECTION.md)
- [Rebuild current state when RepNotify and RPC order varies](K-CODE-UE-REPNOTIFY-ORDER.md)
- [Retry an operation after an ambiguous timeout](K-CODE-SERVICE-RETRY-INTENT.md)

Related reading includes [MATCH-RESULT-SETTLEMENT](K-CODE-MATCH-RESULT-SETTLEMENT.md).

### Gameplay and assets

- [Choose the ASC lifetime across respawn and possession](K-CODE-UE-GAS-OWNER-AVATAR.md)
- [Balance ability commitment, cancellation and prediction](K-CODE-UE-GAS-ACTIVATION-EXIT.md)
- [Define effect refresh, stacking and expiration](K-CODE-UE-GAS-EFFECT-STACKS.md)
- [Load only the needed asset bundle and reject outdated results](K-CODE-UE-ASSET-BUNDLE-REQUEST.md)

Related reading includes [UE-TAGQUERY-EMPTY-MATCH](K-CODE-UE-TAGQUERY-EMPTY-MATCH.md), [UE-GAS-CUE-EXECUTE-VS-ADD](K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD.md), [UE-ASSET-IMPORT-RESIDENCY](K-CODE-UE-ASSET-IMPORT-RESIDENCY.md).

### Measurement and regression

- [Compare tick prerequisites with event-driven refresh](K-CODE-UE-TICK-ORDER-MEASUREMENT.md)
- [Measure structural churn before moving a hot loop to ECS](K-CODE-ECS-STRUCTURAL-CHANGE-BUDGET.md)
- [Prove replication behavior with a network test matrix](K-CODE-UE-NETWORK-REGRESSION-MATRIX.md)

Related reading includes [PERFORMANCE-MEASUREMENT](K-CODE-PERFORMANCE-MEASUREMENT.md), [UE-PIE-VERIFICATION](K-CODE-UE-PIE-VERIFICATION.md), [CHANGE-TESTS](K-CODE-CHANGE-TESTS.md).

## Applicability and exceptions

Use the smallest case that exposes the question. A standalone test can establish arithmetic, while owning connection, replication and rollback require separate observations. Select only the branches that match the product.

## Checks

Add a second bonus policy and remove the UI. Replay approval, rejection, duplicate delivery, a delayed callback after travel and a late join. Compare authoritative values, client display, cleanup count, files changed and frame cost. Explain any difference before expanding the change.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Gameplay Framework - core classes](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-framework-in-unreal-engine)
- [Epic Using Gameplay Abilities - lifecycle and execution policies](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-abilities-in-unreal-engine)
- [Epic Automation Test Framework - test design](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)
- [Martin Fowler - Branch by Abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)

See also [K-CODE-CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.md), [K-CODE-PRINCIPLE-REUSE](K-CODE-PRINCIPLE-REUSE.md).
