---
id: K-CODE-RTR-GGX
title: "Why does a GGX highlight change width unexpectedly?"
summary: "Trace user roughness to the distribution parameter and check whether the visibility term already includes the denominator."
kind: reference
scope: "Isotropic GGX with height-correlated Smith and positive roughness"
keywords: ["GGX","Trowbridge-Reitz","Smith visibility","roughness","Beckmann","Blinn-Phong","거칠기","정반사 로브","하이라이트 폭","스미스 가시성"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MICROFACET]
---

# Why does a GGX highlight change width unexpectedly?

## Guidance

For the illustrated mapping alpha is roughness squared. D uses alpha squared again. Multiply D and F by the combined visibility term in Eq. 9.43 once.

## Applicability and exceptions

Other parameter mappings exist. A perfect mirror needs special treatment. A peak alone cannot measure total reflection.

## Checks

Roughness 0.5 gives alpha 0.25 and a peak D near 5.093. Compare the combined visibility expression against the original G2 divided by the BRDF denominator.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §9.8.1 · pp. 337–343 · Figs. 9.35–9.37 · Eqs. 9.34–9.47

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
