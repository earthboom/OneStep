---
id: K-CODE-RTR-ANGLE-NORMALS
title: "How do you smooth vertex normals without changing them when a planar face is split?"
summary: "Weight each unit face normal by its angle at the corner within the same smooth region."
kind: reference
scope: "Normal generation from oriented polygon meshes"
keywords: ["angle-weighted vertex normal","smoothing groups","crease angle normals","corner angle weighting","각도 가중 정점 법선","스무딩 그룹","이면각 법선 경계","코너 각도 가중"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-WATERTIGHT-MESH, K-CODE-RTR-VERTEX]
---

# How do you smooth vertex normals without changing them when a planar face is split?

## Guidance

Accumulate angle-weighted unit normals and normalize, separately on sides of a hard edge. Use authored smoothing groups or a crease-angle policy where appropriate.

## Applicability and exceptions

Degenerate corners need handling. A single threshold may erase intentionally sharp creases. A cone tip can require distinct normals at one position.

## Checks

Split a 90° face corner into two 45° contributions. The weighted direction stays the same. An equal-weight test with one perpendicular neighbor shifts by 18.43°.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.3.4 · pp. 694–696 · Figs. 16.11–16.12 · Eq. 16.1

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).
