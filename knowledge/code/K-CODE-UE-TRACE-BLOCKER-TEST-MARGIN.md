---
id: K-CODE-UE-TRACE-BLOCKER-TEST-MARGIN
title: Diagnose a failing "blocker stops the traces" test before blaming the trace or query code
summary: When a test that expects an obstacle to stop a fan of line traces starts letting some through, log each ray's ordered hits first. If no failing ray ever touched the obstacle, the obstacle does not cover the aimed rays and the fixture's geometric margin, not the query pipeline, is the suspect; measure the obstacle's physics bounds against the ray path and the aim tolerance.
kind: method
scope: Unreal Engine automation or PIE tests that fire several line traces (a cone or grid) at a target behind a blocking obstacle and assert the target is not hit; applies to other engines with ordered multi-hit traces by analogy only
keywords: [line trace, multi trace, blocking hit, cone trace, trace grid, obstacle coverage, geometric margin, aim tolerance, flaky test, regression triage, FHitResult, TraceEnd, FBodyInstance, GetBodyBounds, LineTraceMultiByChannel, 판정선, 원뿔 판정, 엄폐물, 경계값, 불안정한 테스트]
status: active
checked_at: '2026-12-10'
context:
  engine: Unreal Engine 5.8 source build
  verification: "One project test diagnosed with temporary logs on a dedicated server PIE run; the method was not tried on other tests or engine versions"
---

## Guidance

A "blocker stops the traces" test can fail in two different ways, and they need different owners:

- **Through:** a ray hits the obstacle and still reaches the target. The trace stop rule, collision responses or a query filter is wrong.
- **Around:** a ray never meets the obstacle. The obstacle does not cover that ray. The trace code is not involved; the obstacle's placement, size or pose, or the aim, decides the result.

Tell them apart before reading the query pipeline or bisecting merges:

1. Log every hit of every ray in order: hit actor, component, collision profile, distance, `bBlockingHit`, impact point, trace start and end. In Unreal, hits from one multi trace share `FHitResult::TraceEnd` (the furthest point of the attempted trace, not the impact), so consecutive hits with the same `TraceEnd` belong to one ray.
2. Count rays that hit the target after the obstacle (through) and rays that hit the target without the obstacle (around).
3. For "around", log the obstacle's physics shape in the world, not its actor location or render bounds: for a skeletal mesh, each body's `FBodyInstance::GetBodyBounds()` (world-space bounds of the physics representation), plus whether the mesh evaluates a pose at all. Compare the obstacle edge with each ray's height where it crosses the obstacle plane, and log the floor under the obstacle.
4. Compare that clearance with the test's aim tolerance converted to distance at the obstacle (distance x tan(tolerance)) and with the per-tick movement of the trace start. If the clearance is smaller, the test is at a boundary: sub-degree changes flip it, so a passing run on another branch proves little.

## Applicability and exceptions

- Hits from a multi trace come back ordered by distance and end at the first blocking hit, so "through" requires the obstacle hit to be non-blocking for that channel or a code path that ignores the block. Check the channel response before concluding.
- Grouping by `TraceEnd` fails if two rays share an end point; log a ray index instead when the trace code allows it.
- Fixing an "around" failure is a design choice: aim at a point the obstacle covers by construction, assert with an explicit margin, or change the obstacle. Changing the obstacle changes game behavior and needs the owner's decision.
- Temporary logs change nothing at runtime but do enter the built binary; rebuild after removing them.

## Checks

- Report through and around counts separately; a failure description that says only "N rays reached the target" hides which case it is.
- Before blaming a merge, confirm the failing rays touched the obstacle at all.
- When the fixture is fixed, rerun it several times and confirm the lowest clearance exceeds the aim tolerance at the obstacle distance.

## Evidence

- Engine declarations read 2026-12-10 in a UE 5.8 source build: `Runtime/Engine/Classes/Engine/HitResult.h:74-83` (`TraceEnd` comment: "End location of the trace; this is NOT where the impact occurred"), `Runtime/Engine/Classes/PhysicsEngine/BodyInstance.h:959-960` (`GetBodyBounds`: "Return bounds of physics representation in world space").
- Task check 2026-12-10 (originating project, dedicated server PIE): every ray that reached the target had no obstacle hit; the obstacle's single body spanned about 92 units at head height, the lowest ray row crossed its plane about 1 unit below the body bounds, and the test's aim tolerance was 1 degree (about 3 units at the obstacle). Project names, assets and logs stay in that project's task folder.
