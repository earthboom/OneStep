---
id: K-CODE-RTR-FRESNEL
title: "Why does glass reflect more at a grazing angle?"
summary: "Evaluate the interface reflectance with the local incidence angle and the indices on both sides."
kind: reference
scope: "External reflection and internal transmission at dielectric boundaries"
keywords: ["Fresnel","Schlick","F0","Snell's law","total internal reflection","critical angle","IOR","프레넬","슐릭 근사","정면 반사율","스넬 법칙","전반사","임계각"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-BRDF]
---

# Why does glass reflect more at a grazing angle?

## Guidance

For real indices square the difference divided by the sum to get normal-incidence reflectance. In a mirror microfacet BRDF use the half vector as the reflecting normal.

## Applicability and exceptions

External Schlick does not capture total internal reflection. Check for it first when going from higher to lower index. Conductors require complex optical data for an exact result.

## Checks

For indices 1 and 1.5, F0 is 0.04 and external Schlick gives 0.07 at 60 degrees. Going from 1.5 to 1 gives a critical angle near 41.81 degrees.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.1.3, 9.5, 9.8 · pp. 302, 316–327, 336–337 · Eqs. 9.1, 9.15–9.20, 9.34

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
