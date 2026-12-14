---
id: K-CODE-RTR-FRUSTUM-CORNER-CONSERVATIVE
title: "Why can six frustum planes retain a disjoint bounding volume?"
summary: "Reject when one plane excludes the entire bound. Near a corner, every plane can admit part of a bound that still misses the volume."
kind: reference
scope: "Frustum edge/corner false positives and conservative culling"
keywords: ["frustum corner false positive","frustum sphere plane conservative","frustum box conservative culling","reciprocal frustum box corner test","절두체 모서리 거짓 양성","절두체 구 평면 보수 검사","절두체 상자 보수 컬링","절두체 상자 역방향 꼭짓점 검사"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-FRUSTUM-CLIP-PLANES, K-CODE-RTR-CONVEX-SEPARATING-AXIS]
---

# Why can six frustum planes retain a disjoint bounding volume?

## Guidance

Use plane support distances for exclusion and full inclusion. If more rejection is worthwhile, test the frustum against box faces or use the full axis set.

## Applicability and exceptions

A six-plane result of possible intersection can be a false positive. This is useful for rendering candidates and insufficient for exact contact classification.

## Checks

Check a bound just beyond a frustum corner. Compare missed visible objects, retained draws and the time cost of extra testing.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.14 · pp. 981–987 · Figs. 22.24–22.27
