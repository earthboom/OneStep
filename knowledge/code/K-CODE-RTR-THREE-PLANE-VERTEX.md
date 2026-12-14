---
id: K-CODE-RTR-THREE-PLANE-VERTEX
title: "When does intersecting three planes yield a unique polyhedron corner?"
summary: "Require independent normals for a unique point and test that point against all remaining half-spaces."
kind: reference
scope: "Three-plane intersection and convex vertices"
keywords: ["three plane intersection determinant","polyhedron vertex half-space test","dependent plane normals","plane closest point nonunit normal","세 평면 교차 행렬식","다면체 꼭짓점 반공간 검사","평면 법선 선형 종속","비단위 법선 평면 최근접점"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-PLANE-BOX-EXTENT]
---

# When does intersecting three planes yield a unique polyhedron corner?

## Guidance

Solve the three plane equations using the normal determinant. Retain a candidate corner only when all defining half-spaces admit it.

## Applicability and exceptions

Pairwise nonparallel normals can still be linearly dependent. The closest point to the origin for plane n dot x plus d equals zero is minus d times n divided by n dot n.

## Checks

Use x=1, y=2 and z=3 as a unique vertex case. Replace the last plane with x+y=3 and verify that the solver recognizes the shared line.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.16 · pp. 990–991 · Eqs. 22.31–22.32
