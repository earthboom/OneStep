---
id: K-CODE-RTR-PARAMETRIC-PATCH
title: "How do patch derivatives reveal a shading seam?"
summary: "Use both partial derivatives to obtain a surface normal and check cross-boundary derivatives as well as shared positions."
kind: reference
scope: "Rectangular and triangular Bézier patches"
keywords: ["tensor product Bézier patch","triangular Bézier patch","surface partial derivatives","C1 patch continuity","텐서곱 베지어 패치","삼각 베지어 패치","곡면 편미분","패치 C1 연속성"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BEZIER-EVAL]
---

# How do patch derivatives reveal a shading seam?

## Guidance

Evaluate u and v basis functions. Cross the two partial derivatives in the expected order. Match edge controls for position continuity and the adjacent control rows for derivative continuity.

## Applicability and exceptions

A zero cross product calls for separate handling. Equal boundary positions alone allow different tangent planes. Respect parameter orientation and scale when matching derivatives.

## Checks

Compare positions, derivative vectors and normals across the seam of two bicubic patches with the same boundary row and different inner rows.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.2.1–17.2.3 · pp. 735–743 · Figs. 17.17–17.26 · Eqs. 17.29–17.42
