---
id: K-CODE-RTR-SPLIT-SUM
title: "Why can split-sum lighting leak at grazing angles?"
summary: "A radial probe filter can accept directions below the real surface horizon."
kind: reference
scope: "Isotropic microfacet specular IBL with a normalized prefilter"
keywords: ["split sum","split integral","BRDF LUT","DFG LUT","grazing reflection","분할 합","분할 적분","BRDF 조회표","환경 BRDF","스치는 각도"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-GGX]
---

# Why can split-sum lighting leak at grazing angles?

## Guidance

Combine the probe sampled at reflection and roughness with a directional response. With Schlick Fresnel the response can use F0 times scale plus bias, indexed by normal-view cosine and roughness.

## Applicability and exceptions

Even isotropic GGX can have an asymmetric lobe at oblique views. A uniform environment hides this directional error.

## Checks

Light only the lower hemisphere. At N·V = 0.25 the chapter example gives 0 directly and about 0.02544 with its radial filter.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.5.2–10.5.3 · pp. 420–424 · Figs. 10.35, 10.37–10.38 · Eqs. 10.37–10.39

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
