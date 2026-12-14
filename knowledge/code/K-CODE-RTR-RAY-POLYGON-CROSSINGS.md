---
id: K-CODE-RTR-RAY-POLYGON-CROSSINGS
title: "How does a flat polygon ray hit become a 2D inclusion test?"
summary: "Hit the polygon plane, drop the dominant normal component, and apply the chosen polygon fill rule with a consistent vertex convention."
kind: reference
scope: "Ray-polygon projection, parity and winding"
keywords: ["ray polygon dominant axis","point in polygon crossings","even odd polygon ray","half open vertex crossing","광선 다각형 지배축 투영","다각형 내부 교차 횟수","홀짝 다각형 채움","정점 통과 반열림 규칙"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RAY-PARAMETER-RANGE]
---

# How does a flat polygon ray hit become a 2D inclusion test?

## Guidance

Filter the plane hit by ray range. Drop the coordinate of largest absolute normal component and count edge crossings to one side of the point.

## Applicability and exceptions

Parity and winding can give different results for self-intersections. Coplanar rays and points exactly on a boundary need explicit policies.

## Checks

Check concave and self-intersecting outlines, a vertex-level crossing, an exact boundary point, and a nearly edge-on planar view.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.9 · pp. 966–970 · Figs. 22.15–22.17 · Eq. 22.17
