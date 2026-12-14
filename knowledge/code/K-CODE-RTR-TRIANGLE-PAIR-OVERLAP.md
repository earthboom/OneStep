---
id: K-CODE-RTR-TRIANGLE-PAIR-OVERLAP
title: "How does triangle-triangle overlap change when the triangles are coplanar?"
summary: "Compare intervals on the line shared by two noncoplanar planes, or use projected 2D overlap in the coplanar case."
kind: reference
scope: "Triangle overlap, orientation predicates and coplanarity"
keywords: ["triangle triangle coplanar overlap","Guigue Devillers orientation test","triangle plane intersection interval","orient3d coplanar degeneracy","삼각형 삼각형 공면 교차","귀그 드빌리에 방향 판정","삼각형 평면 교선 구간","3D 방향 공면 퇴화"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RAY-POLYGON-CROSSINGS]
---

# How does triangle-triangle overlap change when the triangles are coplanar?

## Guidance

Reject a triangle wholly on one side of the other plane. Compare surviving line intervals using consistent orientation signs. For coplanar tests cover both edge crossings and complete containment.

## Applicability and exceptions

Exact point or segment output needs extra work beyond the overlap predicate. Near-zero orientation values may need a robust predicate.

## Checks

Check shared edges, coplanar containment, nearly coplanar triangles and disjoint intervals on the shared line.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.11 · pp. 972–974 · Figs. 22.19–22.20 · Eqs. 22.20–22.21 · [Shewchuk](https://www.cs.cmu.edu/~quake/robust.html)
