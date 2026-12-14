---
id: K-CODE-RTR-LIGHT-PROBES
title: "Why does a moving object glow next to an indoor wall?"
summary: "Probe interpolation can cross a thin wall even when all individual probe values are correct."
kind: reference
scope: "Regular lighting grids and irregular diffuse probe sets"
keywords: ["light probe","irradiance volume","tetrahedral interpolation","probe leaking","라이트 프로브","방사조도 볼륨","사면체 보간","벽 너머 빛샘"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SH-IRRADIANCE]
---

# Why does a moving object glow next to an indoor wall?

## Guidance

Visualize contributing cells, weights and visibility. Separate interior and exterior influence or add probes where the boundary changes rapidly.

## Applicability and exceptions

Higher probe density alone cannot enforce wall visibility. A normal offset can move a lookup into another region.

## Checks

At (0.2,0.3,0.1) in the unit-axis tetrahedron the origin has weight 0.4. If only it is bright, 0.4 reaches the query.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.5.4 · pp. 487–491 · Figs. 11.30–11.31

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
