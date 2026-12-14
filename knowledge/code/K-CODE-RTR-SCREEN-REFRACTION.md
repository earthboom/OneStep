---
id: K-CODE-RTR-SCREEN-REFRACTION
title: "Why does glass pull an object in front of it into its background?"
summary: "A displaced image lookup may cross a foreground depth discontinuity."
kind: reference
scope: "Screen-space refraction or layered depth approximations"
keywords: ["screen-space refraction","refraction depth rejection","rough transmission mip","refraction exit interface","화면 공간 굴절","굴절 깊이 판정","거친 굴절 밉","굴절 출구면"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-COLORED-TRANSMISSION]
---

# Why does glass pull an object in front of it into its background?

## Guidance

Find the offset and reject samples in front of the refractor. Add roughness-dependent filtering or use depth and normals for a second interface when available.

## Applicability and exceptions

Offscreen and hidden samples need a fallback. One entry refraction is a simplification for thick curved volumes.

## Checks

Move a near silhouette across the displaced sample location and inspect the accepted and rejected coordinates.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.5.2 · pp. 626–630 · Figs. 14.36–14.38 · Eqs. 14.26–14.29
