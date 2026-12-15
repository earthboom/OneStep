---
id: "K-CODE-UE-TICK-ORDER-MEASUREMENT"
title: "Compare tick prerequisites with event-driven refresh"
summary: "Define which frame's data must be visible. Compare scheduling choices with matching workloads and observed output age."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["Tick Group","AddTickPrerequisiteActor","AddTickPrerequisiteComponent","TG_PostPhysics","Unreal Insights","프레임 지연","Tick 순서","성능 측정"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-PERFORMANCE-MEASUREMENT","K-CODE-UE-COMPONENT-START-STATE"]}
---

# Compare tick prerequisites with event-driven refresh

## Guidance

Define which frame's data must be visible. Compare scheduling choices with matching workloads and observed output age.

A Tick Group chooses a frame phase. TG_PostPhysics follows physics simulation. AddTickPrerequisiteActor or AddTickPrerequisiteComponent expresses a dependency on a specific producer. For sparse changes consider a notification plus initial snapshot. Instrument producer and reader with a frame number, update count and elapsed time. Inspect Unreal Insights traces with the same build, hardware and scene.

## Applicability and exceptions

Continuous interpolation may need per-frame evaluation. A lower mean CPU cost can hide an extra frame of latency or a burst of deferred work.

## Checks

Run idle, single update, burst, pause and reactivation. Compare p50 and p95 frame time, maximum data age and lost updates. Include first display and replacement of the producer.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Actor Ticking - groups and dependencies](https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-ticking-in-unreal-engine)
- [Epic Unreal Insights - tracing](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine)

See also [K-CODE-PERFORMANCE-MEASUREMENT](K-CODE-PERFORMANCE-MEASUREMENT.md), [K-CODE-UE-COMPONENT-START-STATE](K-CODE-UE-COMPONENT-START-STATE.md).
