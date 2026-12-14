---
id: K-CODE-RTR-BILINEAR
title: "Which four texels contribute to a bilinear lookup?"
summary: "Measure each fractional offset from texel centers and multiply the horizontal and vertical weights."
kind: reference
scope: "Normalized UVs with texel centers at half-integer texel coordinates"
keywords: ["bilinear interpolation","nearest neighbor","bicubic filtering","texel center","magnification","이중선형 보간","바이리니어","최근접 필터","바이큐빅","텍셀 중심","확대 필터"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-TEXTURE-UV]
---

# Which four texels contribute to a bilinear lookup?

## Guidance

For a manual lookup compute UV times dimensions minus 0.5, floor to get the first center index and retain the fraction. Interpolate each row, then interpolate the results. Nearest uses one texel and cubic filters use a wider neighborhood.

## Applicability and exceptions

The half offset here explains center indexing in the derivation. A hardware sampler handles its own convention. Apply addressing to out-of-range neighbors. Four base texels may be inadequate for minification.

## Checks

At UV (0.32,0.29) on 256² the first index is (81,73), the fraction is (0.42,0.74), the upper-right weight is 0.3108 and the four weights sum to one.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§6.1–6.2.1 · pp. 170, 176–181 · Figs. 6.8–6.12 · Eqs. 6.1–6.2

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
