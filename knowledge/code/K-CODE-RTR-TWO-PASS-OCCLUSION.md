---
id: K-CODE-RTR-TWO-PASS-OCCLUSION
title: "How can previous-frame occlusion guide rendering without losing disocclusions?"
summary: "Use previous depth to select early draws, then retest rejected candidates against current-frame depth."
kind: reference
scope: "Temporal coherence with same-frame recovery in Hi-Z culling"
keywords: ["two-pass occlusion culling","previous frame depth reuse","disocclusion recovery cull","current frame Hi-Z retest","2패스 가림 컬링","이전 프레임 깊이 재사용","가림 해제 복구","현재 프레임 Hi-Z 재검사"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-HIZ-FARTHEST-DEPTH]
---

# How can previous-frame occlusion guide rendering without losing disocclusions?

## Guidance

Render predicted visible objects using current transforms. Build current depth from actual occluders and retest everything rejected in the first pass before final visibility.

## Applicability and exceptions

Previous-frame depth can hide newly visible objects when the camera or occluders move. The recovery pass inherits the correctness and cost of its current depth bounds.

## Checks

Rotate the camera rapidly at a doorway, remove an occluder, and compare accepted visibility with a culling-off reference.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.7.2 · pp. 848–850

[Haar and Aaltonen, GPU-Driven Rendering Pipelines](https://advances.realtimerendering.com/s2015/index.html).
