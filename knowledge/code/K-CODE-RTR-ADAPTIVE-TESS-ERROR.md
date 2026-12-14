---
id: K-CODE-RTR-ADAPTIVE-TESS-ERROR
title: "Why can a midpoint flatness test miss a curved edge?"
summary: "An inflection can cross its chord at the midpoint, even while quarter points deviate."
kind: reference
scope: "Screen-space error tests and split-and-dice tessellation"
keywords: ["adaptive tessellation error","Bezier midpoint flatness","split and dice tessellation","restricted quadtree stitching","적응형 테셀레이션 오차","베지어 중점 평탄도","분할 후 테셀레이션","제한 쿼드트리 접합"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FRACTIONAL-TESS, K-CODE-RTR-BEZIER-EVAL]
---

# Why can a midpoint flatness test miss a curved edge?

## Guidance

Use more than one deterministic sample or an appropriate conservative deviation bound. Combine projected scale and silhouette needs with a tessellation budget. Split large patches and stitch restricted quadtree neighbors where useful.

## Applicability and exceptions

The sharing invariant is on the boundary, even when interior limits differ. Test camera motion for popping and swimming. An isolated normal or point sample may miss extrema.

## Checks

For control points (0,0), (1,1), (2,−1), (3,0), the chord error at t=0.5 is zero and at t=0.25 is 0.28125.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.6.2 · pp. 770–775 · Figs. 17.58–17.62 · Eqs. 17.71–17.73

[Chapter 17 CPU example](../sources.md#src-rtr4-study-evidence).
