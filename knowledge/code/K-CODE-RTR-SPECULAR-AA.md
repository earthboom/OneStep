---
id: K-CODE-RTR-SPECULAR-AA
title: "Why do highlights flicker as normal detail shrinks?"
summary: "Retain subpixel directional spread as well as the average normal when building coarser levels."
kind: reference
scope: "Normal distributions and roughness during material filtering"
keywords: ["specular aliasing","specular antialiasing","Toksvig","LEAN mapping","normal variance","glints","정반사 앨리어싱","하이라이트 깜박임","법선 분산","노멀 맵 밉맵","광택 변화"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MIPMAP]
---

# Why do highlights flicker as normal detail shrinks?

## Guidance

Use the length before renormalization, slope moments or precomputed roughness adjustments. Check geometric curvature separately. Compare against supersampled linear shading.

## Applicability and exceptions

Unit-length reconstruction may erase the length cue. Toksvig was derived for Blinn-Phong. GGX slope variance is undefined. A smooth fit may also erase intended glints.

## Checks

Averaging unit normals (±0.6,0,0.8) gives length 0.8. Toksvig changes exponent 32 to about 3.56 in this example.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §9.13.1 · pp. 367–372 · Figs. 9.49–9.51 · Eq. 9.76

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
