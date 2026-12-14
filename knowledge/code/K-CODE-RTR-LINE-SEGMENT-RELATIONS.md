---
id: K-CODE-RTR-LINE-SEGMENT-RELATIONS
title: "When do two line parameters indicate a true segment intersection?"
summary: "Apply both finite ranges, classify parallel and collinear cases, and verify coincidence for skew lines in 3D."
kind: reference
scope: "2D segment intersection and 3D closest approach"
keywords: ["2D segment perp dot","collinear segment overlap","3D skew lines closest approach","segment intersection signed denominator","2D 선분 수직 내적","공선 선분 구간 겹침","3D 꼬인 직선 최근접점","선분 교차 분모 부호"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RAY-PARAMETER-RANGE]
---

# When do two line parameters indicate a true segment intersection?

## Guidance

In 2D use the perpendicular dot or signed determinant and test both parameters. When directions are parallel, test for collinearity before comparing projected segments. In 3D check whether the closest pair coincides.

## Applicability and exceptions

The 3D infinite-line closest points can lie beyond the finite segments. Zero-length segments need point handling.

## Checks

Compare reversed endpoint order, parallel separation, collinear overlap, endpoint touch and skew segments with interior closest points.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.15 · pp. 987–990 · Eqs. 22.28–22.30
