---
id: K-CODE-RTR-SHADING-FREQUENCY
title: "Why can a highlight disappear inside a large triangle?"
summary: "Interpolating dark vertex colors cannot recover a bright interior peak. Interpolate surface data and evaluate the peak per pixel."
kind: reference
scope: "Rasterization of nonlinear shading on coarse meshes"
keywords: ["per-vertex shading","per-pixel shading","Gouraud shading","Phong shading","flat shading","normal interpolation","renormalization","정점별 셰이딩","픽셀별 셰이딩","구로 셰이딩","퐁 셰이딩","법선 보간","재정규화"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADING]
---

# Why can a highlight disappear inside a large triangle?

## Guidance

Normalize vertex normals first if their lengths differ unintentionally. Renormalize after interpolation. Derive point-light and view directions from the interpolated position so distances are retained until the subtraction.

## Applicability and exceptions

Intentional flat shading can use one value per face. Uniformly scaled normals may only need normalization after interpolation. For nonuniform scale, also use a suitable normal transform.

## Checks

The midpoint of unit normals (1,0) and (0,1) has length about 0.707. Compare per-vertex and per-pixel shading on a two-triangle plane with a highlight between vertices.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§5.3.1–5.3.2 · pp. 117–125 · Figs. 5.9–5.12

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
