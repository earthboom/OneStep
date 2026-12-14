---
id: K-CODE-RTR-EDGE-STITCHING
title: "Why can a T-junction show a seam even when edges touch?"
summary: "The two sides traverse and interpolate different boundary segments."
kind: reference
scope: "Mismatched tessellation and T-vertices between neighboring surfaces"
keywords: ["edge stitching","T-junction mesh","T-vertex interpolation","tessellation boundary samples","메시 경계 접합","T 접합 메시","T 정점 보간","테셀레이션 경계 샘플"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PATCHES]
---

# Why can a T-junction show a seam even when edges touch?

## Guidance

Share boundary samples and retriangulate both sides. Match the shading data that should be continuous at the common boundary.

## Applicability and exceptions

Curved boundaries can split geometrically. Collinear planar edges can still show precision or shading discontinuities. A naive fan can produce zero-area triangles.

## Checks

With endpoint values 0 and 1, the long edge midpoint is 0.5. A short-side endpoint of 0.8 gives a 0.3 discontinuity at the same position.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.2.2 · pp. 689–690 · Figs. 16.8–16.9

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).
