---
id: K-CODE-RTR-TRIANGULATE-POLYGON
title: "How do you triangulate a concave or warped polygon?"
summary: "Validate and project polygon loops, then choose triangles that preserve the intended interior."
kind: reference
scope: "Polygon import and offline triangulation"
keywords: ["ear clipping","Newell polygon normal","polygon bridge edges","warped quad triangulation","귀 자르기 삼각분할","뉴얼 다각형 법선","다각형 구멍 다리 변","뒤틀린 사각형 삼각분할"]
status: active
checked_at: "2026-12-12"
---

# How do you triangulate a concave or warped polygon?

## Guidance

For a simple loop, clip convex ears whose diagonals stay inside and whose interiors contain no other vertices. Use a stable projected plane for near-planar input and respect hole loops.

## Applicability and exceptions

Self-intersections, badly warped polygons and near-zero areas need explicit handling. A quad diagonal changes the interpolation of UVs and baked attributes.

## Checks

For a simple nondegenerate loop without holes, check n−2 triangles, winding and area. Compare both valid diagonals of a convex quad using the intended UV or color data.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.2–16.2.1 · pp. 683–688 · Figs. 16.1–16.7
