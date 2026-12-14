---
id: K-CODE-RTR-REPROJECTION-DEPTH
title: "Which two depths decide a reverse reprojection cache hit?"
summary: "Compare the predicted previous-frame depth of the current surface with the previous depth at the predicted UV."
kind: reference
scope: "Reuse of cached screen-space shading"
keywords: ["reverse reprojection","forward reprojection","reprojected depth","disocclusion","shading cache","역방향 재투영","순방향 재투영","이전 깊이 검사","가림 해제","셰이딩 캐시"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TEMPORAL-AA]
---

# Which two depths decide a reverse reprojection cache hit?

## Guidance

Project the current surface using previous pose and camera. Reject previous samples beyond the view or inconsistent with the old depth.

## Applicability and exceptions

A matching old depth does not guarantee unchanged lighting. New visibility needs freshly evaluated data. Forward warping also needs overlap and hole handling.

## Checks

At previous UV x=3 reject expected depth 0.72 against cached 0.41. With matching 0.72 accept the depth test.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.2 · pp. 522–523 · Fig. 12.6 · Eq. 12.2 · [Nehab et al., §3.2](https://gfx.cs.princeton.edu/gfx/pubs/Nehab_2007_ARS/NehEtAl07.pdf#page=4)

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
