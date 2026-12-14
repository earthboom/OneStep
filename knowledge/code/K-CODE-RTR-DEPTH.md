---
id: K-CODE-RTR-DEPTH
title: "Why do distant surfaces flicker as the near plane approaches the eye?"
summary: "Perspective depth compresses far distances. Check the near plane and how the depth format distributes values."
kind: reference
scope: "Perspective depth mapping and visibility in a raster pipeline"
keywords: ["depth precision","reversed Z","z-fighting","near plane","far plane","logarithmic depth","multiple frusta","깊이 정밀도","역방향 깊이","깊이 충돌","근평면","원평면","로그 깊이","다중 절두체"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-PROJECTION]
---

# Why do distant surfaces flicker as the near plane approaches the eye?

## Guidance

Depth after perspective division has a constant and a reciprocal-distance term. Moving the near plane away from the eye can improve distant separation. In [0,1] floating point, reversed Z places distant depths near zero where representable values are denser.

## Applicability and exceptions

Check actual overlap first. Match projection, clear value, comparison and depth reconstruction. Reversing uniform fixed-point steps alone preserves their spacing. Logarithmic depth and multiple frusta have interpolation or extra rendering costs.

## Checks

From Eq. 4.74, clip w = −z and NDC depth = (d z + e)/(−z) = −d − e/z. For near 10 and far 110, axial distances 10, 60, 110 map to −1, 0.8333, 1. The sign follows directly from division.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.7.2 · pp. 99–102 · Figs. 4.21–4.22 · Eqs. 4.74, 4.77–4.79 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 100

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence) for the inputs and outputs. No GPU measurements were made.
