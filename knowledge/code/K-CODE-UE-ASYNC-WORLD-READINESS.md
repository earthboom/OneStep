---
id: "K-CODE-UE-ASYNC-WORLD-READINESS"
title: "Reject stale completion after travel or object reuse"
summary: "Check object validity and current request identity independently before publishing readiness."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["UObject","TWeakObjectPtr","TObjectPtr","UPROPERTY","EndPlay","BeginPlay","readiness","stale callback","초기화","맵 이동","비동기","로딩 완료"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-LOADMAP-TEARDOWN-ORDER","K-CODE-CONCURRENCY-LIFETIMES"]}
---

# Reject stale completion after travel or object reuse

## Guidance

Check object validity and current request identity independently before publishing readiness.

A reflected UPROPERTY holding a TObjectPtr can keep a UObject reachable. TWeakObjectPtr observes without retaining. Neither identifies the current use. Capture a weak target and generation. On the owning thread resolve the target, compare generation and World, then apply. Close the generation before releasing bindings in EndPlay. Subscribe and evaluate the current snapshot on one serialized path to catch facts that arrived before BeginPlay.

## Applicability and exceptions

EndPlay can precede destruction. Streaming can bring the same instance back. Include a session ID if counters can reset.

## Checks

Start A, reuse for B, complete B then A. Expect B once and no A effects. Reverse two prerequisites, deliver each twice and retry after failure.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Object Pointers - GC and reference table](https://dev.epicgames.com/documentation/en-us/unreal-engine/object-pointers-in-unreal-engine)
- [Epic Actor Lifecycle - EndPlay](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-actor-lifecycle)
- [Epic Travelling in Multiplayer - seamless travel](https://dev.epicgames.com/documentation/en-us/unreal-engine/travelling-in-multiplayer-in-unreal-engine)

See also [K-CODE-UE-LOADMAP-TEARDOWN-ORDER](K-CODE-UE-LOADMAP-TEARDOWN-ORDER.md), [K-CODE-CONCURRENCY-LIFETIMES](K-CODE-CONCURRENCY-LIFETIMES.md).
