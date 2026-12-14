---
id: K-CODE-RTR-MICROFACET
title: "Which tiny mirrors send the light to the camera?"
summary: "Look up the half-vector density, local Fresnel response and joint visibility of the relevant microfacets."
kind: reference
scope: "Single reflection by mirror microfacets with light and eye above the surface"
keywords: ["microfacet","NDF","Smith masking","visible normals","half vector","masking-shadowing","미세면","법선 분포 함수","가시 법선","하프 벡터","마스킹","섀도잉"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-BRDF]
---

# Which tiny mirrors send the light to the camera?

## Guidance

Normalize the sum of light and view directions. D describes area by orientation. G2 tests both paths statistically. F uses the facet incidence angle.

## Applicability and exceptions

Visible-normal density also needs projected area and normalization. The geometry term omits light returning through other facets.

## Checks

When view and light coincide and G1 is 0.6, independent multiplication yields 0.36 even though the two visibility events coincide.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.6–9.8 · pp. 327–337 · Figs. 9.27, 9.31–9.34 · Eqs. 9.21–9.34 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 333

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
