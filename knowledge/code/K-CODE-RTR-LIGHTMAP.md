---
id: K-CODE-RTR-LIGHTMAP
title: "Why do lightmap seams survive nonoverlapping UVs?"
summary: "Filtering can cross chart boundaries, and opposite edges of a split may reconstruct different lighting."
kind: reference
scope: "Surface lightmaps for fixed geometry"
keywords: ["lightmap","light map UV","baking","chart bleeding","directional lightmap","라이트맵","베이킹","라이트맵 UV","차트 이음새","방향성 라이트맵"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-IRRADIANCE-MAP]
---

# Why do lightmap seams survive nonoverlapping UVs?

## Guidance

Separate sampled footprints at all used mip levels. Compare both sides of a split at the same 3D position. Keep material detail separate from baked illumination.

## Applicability and exceptions

A fixed-normal irradiance value cannot respond to a new normal. For directional bakes also check tangent frames and interpolated directions.

## Checks

With 25 percent of the weight on a black neighboring chart, a unit texel becomes 0.75. Extending the bright edge restores 1.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.5.1–11.5.2, 11.5.4 · pp. 473–478, 484–487 · Figs. 11.22–11.24, 11.27–11.29

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
