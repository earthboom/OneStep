---
id: K-CODE-RTR-SH-IRRADIANCE
title: "Why do nine RGB coefficients work for diffuse lighting?"
summary: "Cosine convolution suppresses high angular frequencies so the first three complete SH bands often suffice."
kind: reference
scope: "Low-frequency distant irradiance stored in orthonormal real SH"
keywords: ["spherical harmonics","SH9","zonal harmonics","SH projection","irradiance coefficients","구면 조화 함수","구면조화함수","구면 조화 계수","구면 투영","대역별 계수"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-IRRADIANCE-MAP]
---

# Why do nine RGB coefficients work for diffuse lighting?

## Guidance

Project incoming radiance with solid angle weights. Convert bands 0, 1 and 2 to irradiance with factors π, 2π/3 and π/4. Evaluate the nine basis functions at the normal.

## Applicability and exceptions

Check whether the coefficients already encode irradiance or irradiance divided by π. A mirror needs substantially more directional detail.

## Checks

Use constant input to isolate band zero. Then compare a directional input with direct cosine convolution and inspect the dark side.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.3.2, 10.6.1 · pp. 398–401, 427–431 · Figs. 10.21, 10.43–10.45 · Eqs. 10.40–10.41 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 429

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
