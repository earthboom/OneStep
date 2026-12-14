---
id: K-CODE-RTR-XR-DEPTH-REPROJECTION
title: "Why are there holes after depth reprojection from a translated XR view?"
summary: "Reproject known visible samples with depth. Newly exposed surfaces and changing scene attributes require additional information."
kind: reference
scope: "Positional timewarp, disocclusion and frame extrapolation"
keywords: ["positional timewarp","XR depth reprojection holes","spacewarp frame extrapolation","VR disocclusion translation","위치 타임워프","XR 깊이 재투영 구멍","스페이스워프 프레임 외삽","VR 평행 이동 가림 해제"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-ROTATIONAL-TIMEWARP, K-CODE-RTR-REPROJECTION-DEPTH, K-CODE-RTR-VELOCITY-BUFFER]
---

# Why are there holes after depth reprojection from a translated XR view?

## Guidance

Reconstruct the previously visible world position and project it into the target eye. Mark previously occluded regions as missing. To predict scene motion, use a supported extrapolation method with image motion or motion vectors when available.

## Applicability and exceptions

A single depth cannot represent multiple transparent layers. A moved surface can keep stale highlights or shadows. Hole filling trades missing pixels for estimates.

## Checks

Move the camera past a near occluder and compare with a fresh render. Check disocclusion holes, transparent particles and a moving highlight independently.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.4.1 · pp. 936–937 · [CPU pinhole check](../sources.md#src-rtr4-study-evidence)
