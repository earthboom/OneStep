---
id: K-CODE-RTR-PORTAL-VISIBILITY
title: "Why can two visits to the same room reveal different objects?"
summary: "Each portal sequence constrains a different part of the viewing volume."
kind: reference
scope: "Cell and portal rendering and conservative potentially visible sets"
keywords: ["portal frustum clipping","cell-based visibility","conservative PVS","multiple portal paths","포털 절두체 클리핑","셀 기반 가시성","보수적 잠재 가시 집합","다중 포털 경로"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FRUSTUM-PLANE-MASK]
---

# Why can two visits to the same room reveal different objects?

## Guidance

Intersect the current viewing volume with each visible portal and recurse into its neighbor. Treat useful clipped visibility regions and duplicate draw submission as separate state.

## Applicability and exceptions

A visited-cell flag alone can discard a new region reached through a second doorway. Scissors conservatively bound irregular openings; transparency can expose overlapping draws.

## Checks

Test a room visible through two apertures with different visible objects, then overlap their projections and verify each visible region and blend result.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.2, §19.5 and §19.7 · pp. 830–831, 837–839, 842–844 · Figs. 19.9, 19.15–19.16, 19.20
