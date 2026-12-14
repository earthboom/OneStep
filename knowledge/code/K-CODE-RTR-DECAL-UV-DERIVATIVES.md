---
id: K-CODE-RTR-DECAL-UV-DERIVATIVES
title: "Why can screen-space decals blur at a depth edge?"
summary: "Neighboring pixels may reconstruct different receivers, producing a decal UV difference that selects an overly coarse mip."
kind: reference
scope: "Projected decal UV gradients and texture filtering"
keywords: ["decal UV derivatives","screen space decal mipmap","decal depth edge fringe","explicit decal gradients","데칼 UV 미분","화면 공간 데칼 밉맵","데칼 깊이 경계 띠","데칼 명시적 기울기"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PROJECTED-DECAL, K-CODE-RTR-QUADS]
---

# Why can screen-space decals blur at a depth edge?

## Guidance

Examine the depth discontinuity and the projected UV footprint when a coarse mip forms a fringe. Compute a surface-consistent gradient or limit the mip range for the decal.

## Applicability and exceptions

A fixed mip can trade edge blur for aliasing under minification. Color and alpha filtering can cause separate fringes, and projecting along a grazing angle can stretch the decal.

## Checks

Compare selected mip, depth, and UV gradients in a moving shot. Check both silhouette edges and a receding continuous receiver.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.2 · p. 890
