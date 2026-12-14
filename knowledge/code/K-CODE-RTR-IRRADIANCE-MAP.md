---
id: K-CODE-RTR-IRRADIANCE-MAP
title: "Should diffuse IBL use the normal or reflection direction?"
summary: "Lambertian irradiance is indexed by the surface normal and contains the incident cosine integral."
kind: reference
scope: "View-independent diffuse response to distant radiance"
keywords: ["irradiance environment map","diffuse IBL","cosine convolution","diffuse probe","irradiance normalization","방사조도 맵","확산 IBL","코사인 합성곱","확산 프로브","환경광 정규화"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-LAMBERT]
---

# Should diffuse IBL use the normal or reflection direction?

## Guidance

Integrate radiance times the positive incident cosine over the hemisphere. Store E and use albedo times E/π, or store E/π and multiply by albedo.

## Applicability and exceptions

Camera-dependent Fresnel or glossy terms need separate handling. Coarse source captures may lose small bright emitters before filtering.

## Checks

Unit radiance over the full sphere gives E = π at every normal. A Lambertian surface with albedo 0.6 should return 0.6.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §10.6 · pp. 424–427 · Figs. 10.39–10.42 · Eqs. 10.2–10.3, 10.14

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
