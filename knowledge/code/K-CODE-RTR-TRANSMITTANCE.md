---
id: K-CODE-RTR-TRANSMITTANCE
title: "Why does one depth make hair look opaque?"
summary: "Store how much light survives to each depth when many translucent layers shadow one another."
kind: reference
scope: "Direct transmission through hair, smoke and layered media"
keywords: ["deep shadow map","opacity shadow map","AVSM","transmittance","hair self-shadow","딥 섀도 맵","불투명도 맵","투과율","머리카락 그림자","연기 그림자"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ALPHA-ORDER]
---

# Why does one depth make hair look opaque?

## Guidance

A deep shadow texel approximates a depth-dependent transmission function. Sample it at the receiver. Adaptive representations keep selected depth and opacity pairs.

## Applicability and exceptions

A single transparent layer cannot represent self-shadowing throughout a volume. Sparse slices and lossy compression can miss rapid changes.

## Checks

For two neutral layers transmitting half each, compare 100% before, 50% between and 25% beyond them.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.8 · pp. 257–259 · Fig. 7.29

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
