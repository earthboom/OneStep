---
id: K-CODE-RTR-INVERTED-HULL
title: "How does an inverted hull make a silhouette outline?"
summary: "Extrude a closed mesh and shade the backfaces that remain exposed around the original mesh."
kind: reference
scope: "Geometry-based silhouette outlines for opaque meshes"
keywords: ["inverted hull","backface shell","extruded silhouette","outline smooth normals","역방향 셸","뒷면 셸","메시 확장 실루엣","윤곽선 확장용 법선"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RIM-OUTLINE]
---

# How does an inverted hull make a silhouette outline?

## Guidance

Keep the original mesh to occlude the shell interior. Use outline extrusion normals shared across split vertices where needed, or bridge the gaps with geometry.

## Applicability and exceptions

Under perspective, a small lateral world offset projects to approximately focal length in pixels times offset divided by depth. Concave regions, intersections and open meshes need visual checks.

## Checks

At focal length 800 px and offset 0.01, a lateral expansion projects to 4 px at depth 2 and 1 px at depth 8.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.2.2 · pp. 657–661 · Figs. 15.7–15.12

[Chapter 15 CPU example](../sources.md#src-rtr4-study-evidence).
