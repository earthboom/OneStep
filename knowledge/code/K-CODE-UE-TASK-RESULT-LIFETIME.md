---
id: "K-CODE-UE-TASK-RESULT-LIFETIME"
title: "Publish worker results safely across world shutdown"
summary: "Separate scheduling, object lifetime and data synchronization. Apply worker output only if its request is still current."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["UE::Tasks","prerequisites","Launch","thread safety","data race","snapshot","작업 취소","스레드","비동기 종료","동시성"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-CONCURRENCY-LIFETIMES"]}
---

# Publish worker results safely across world shutdown

## Guidance

Separate scheduling, object lifetime and data synchronization. Apply worker output only if its request is still current.

In UE::Tasks, Launch schedules work and prerequisites express completion dependencies. Capture owned values on the thread that manages gameplay. Compute on that snapshot. Deliver the result on the owning thread and validate the request generation again. On shutdown stop accepting work, invalidate pending publication and arrange completion before releasing resources that workers still access.

## Applicability and exceptions

A retained pointer does not synchronize conflicting writes. A cancellation flag alone does not join a task. Avoid a blocking wait on a thread the completion itself needs.

## Checks

Pause after capture, replace the World, then release the worker. Require no stale write, one cleanup and a successful fresh request. Repeat with cancellation before dispatch and after computation.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Tasks System - launching and prerequisites](https://dev.epicgames.com/documentation/en-us/unreal-engine/tasks-systems-in-unreal-engine)
- [Epic Object Pointers - GC and reference table](https://dev.epicgames.com/documentation/en-us/unreal-engine/object-pointers-in-unreal-engine)
- [C++ draft intro.races - synchronization](https://eel.is/c++draft/intro.races)
- [C++ Core Guidelines - CP.2](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)

See also [K-CODE-CONCURRENCY-LIFETIMES](K-CODE-CONCURRENCY-LIFETIMES.md).
