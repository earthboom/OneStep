---
id: K-CODE-RTR-SUBDIVISION-SCHEMES
title: "When are Loop and Catmull–Clark subdivision useful?"
summary: "Loop refines triangles into triangles; Catmull–Clark creates quads and has regular bicubic B-spline regions."
kind: reference
scope: "Subdivision limit surfaces from triangle and polygon control cages"
keywords: ["Loop subdivision stencil","Catmull-Clark limit surface","extraordinary vertex valence","control cage refinement","루프 서브디비전 스텐실","캣멀 클라크 극한 곡면","특이 정점 연결 변 수","제어 케이지 세분화"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BSPLINE-LOCAL, K-CODE-RTR-WATERTIGHT-MESH]
---

# When are Loop and Catmull–Clark subdivision useful?

## Guidance

Track refinement connectivity and position stencils separately. An interior Loop vertex is regular at valence six, and a regular Catmull–Clark quad region uses valence four.

## Applicability and exceptions

Boundary and crease rules differ from smooth interior masks. Finite refinement points need not lie on the limit surface. Approximating schemes can shrink features.

## Checks

Compare subdivision and limit-normal evaluation on a regular patch, a boundary and an extraordinary ring. Count the four subtriangles per Loop triangle per uniform level.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.5.1–17.5.2 · pp. 758–763 · Figs. 17.43–17.49 · Eqs. 17.61–17.66

[Pixar OpenSubdiv, Subdivision Surfaces](https://opensubdiv.org/docs/subdivision_surfaces.html).
