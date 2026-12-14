---
id: K-CODE-RTR-FEATURE-ADAPTIVE-SUBDIV
title: "How do feature-adaptive methods render Catmull–Clark patches efficiently?"
summary: "Evaluate regular bicubic patches directly and refine or traverse only where topology and sharp features require it."
kind: reference
scope: "GPU evaluation of Catmull–Clark limit surface patches"
keywords: ["feature adaptive subdivision","OpenSubdiv transition patch","Catmull-Clark adaptive quadtree","bicubic patch stencil table","특징 적응형 서브디비전","OpenSubdiv 전이 패치","캣멀 클라크 적응형 쿼드트리","3차 패치 스텐실 테이블"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-SUBDIVISION-SCHEMES, K-CODE-RTR-FRACTIONAL-TESS]
---

# How do feature-adaptive methods render Catmull–Clark patches efficiently?

## Guidance

Analyze topology and precompute stencil indices. Use transition patches to match levels in FAS, or traverse a precomputed quadtree within each original face to select its evaluation patch.

## Applicability and exceptions

A fast Bézier approximation may match regular faces exactly while needing extra tangent treatment elsewhere. Check crease behavior and precision at patch boundaries.

## Checks

Compare uniform and adaptive evaluations in a fixed view, with vertex count, projected error and close-ups on transition edges.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.6.3 · pp. 775–780 · Figs. 17.63–17.70

[Pixar OpenSubdiv, Feature Adaptive Representation](https://github.com/PixarAnimationStudios/OpenSubdiv/blob/dev/documentation/far_overview.rst).
