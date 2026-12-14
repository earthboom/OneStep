---
id: K-CODE-RTR-HAIR-SCATTERING-PATHS
title: "What gives hair a second tinted highlight or a bright backlit rim?"
summary: "R is interface reflection, TT is through-fiber transmission and TRT is a longer path with one inner reflection."
kind: reference
scope: "Hair fiber BSDF and aggregate strand lighting"
keywords: ["Marschner hair BSDF","hair R TT TRT","fiber glints","dual hair scattering","마르슈너 헤어 BSDF","머리카락 R TT TRT","섬유 글린트","헤어 이중 산란"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TRANSMITTANCE]
---

# What gives hair a second tinted highlight or a bright backlit rim?

## Guidance

Inspect primary reflection, backlit transmission and the colored secondary lobe separately. Treat deep shadowing and interstrand scattering as volume-level inputs.

## Applicability and exceptions

A single nearest depth does not preserve clump density. Long overlapping strands can require order-independent blending or coverage methods.

## Checks

Rotate a single light from front to back, then compare the lobes and the effect of separate multiple scattering in blond hair.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§14.7.1–14.7.2 · pp. 640–646 · Figs. 14.47–14.51
