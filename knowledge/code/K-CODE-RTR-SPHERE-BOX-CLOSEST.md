---
id: K-CODE-RTR-SPHERE-BOX-CLOSEST
title: "Why does clamping the sphere center to the box yield a solid overlap test?"
summary: "Clamp the center to the box to find the closest solid point, then compare squared distance with squared radius."
kind: reference
scope: "Sphere-box proximity and SIMD distance calculation"
keywords: ["sphere box closest point","sphere AABB clamp test","sphere OBB local test","sphere box SIMD distance","구 상자 최근접점","구 AABB 클램프 검사","구 OBB 로컬 검사","구 상자 SIMD 거리"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BOUNDING-VOLUME-FIT]
---

# Why does clamping the sphere center to the box yield a solid overlap test?

## Guidance

For each coordinate, find the excess beyond the box bounds. Sum the squares and reject when the sum exceeds radius squared. Use local orthonormal axes for OBBs.

## Applicability and exceptions

A center inside a solid has zero closest-point distance. For hollow surfaces, use a different containment and contact rule. Early branches and vectorized max suit different loads.

## Checks

Test a center inside, corner near misses and tangents to a face or edge. Compare scalar and SIMD variants on representative inputs.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.13.2 · pp. 977–978 · Eq. 22.25
