---
id: K-CODE-RTR-LOOP-BLINN
title: "How does a pixel shader fill a quadratic Bézier boundary?"
summary: "Rasterize its control triangle and evaluate u squared minus v at interpolated canonical coordinates."
kind: reference
scope: "Analytic antialiased vector contours and outline fonts"
keywords: ["Loop-Blinn rendering","analytic Bézier coverage","canonical parabola test","control triangle glyph","루프 블린 렌더링","해석적 베지어 커버리지","표준 포물선 부호 판정","글리프 제어 삼각형"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BEZIER-EVAL, K-CODE-RTR-SDF-GLYPHS]
---

# How does a pixel shader fill a quadratic Bézier boundary?

## Guidance

Assign vertex coordinates (0,0), (0.5,0) and (1,1). Evaluate u squared minus v and choose the sign for the required side of the curve. Combine with the fill mesh for the rest of a closed path.

## Applicability and exceptions

The implicit value gives a side test. Estimate pixel coverage around the boundary separately. Respect orientation, holes and where multiple contour elements meet.

## Checks

Evaluate a quadratic from the three canonical controls: the resulting u=t and v=t squared give zero on the boundary.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.1.2 · pp. 725–726 · Figs. 17.8–17.9 · Eq. 17.13

[Chapter 17 CPU example](../sources.md#src-rtr4-study-evidence).

[Loop and Blinn, original paper](https://www.microsoft.com/en-us/research/wp-content/uploads/2005/01/p1000-loop.pdf#page=1).
