---
id: K-CODE-RTR-METALLIC
title: "Why is a plastic highlight white while copper reflection is tinted?"
summary: "Route base color to subsurface albedo for a typical dielectric and to normal-incidence reflectance for bare metal."
kind: reference
scope: "Opaque metallic workflow under neutral illumination"
keywords: ["metallic","metalness","conductor","dielectric","base color","specular color","금속성","금속도","도체","유전체","기본색","정반사색"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-FRESNEL]
---

# Why is a plastic highlight white while copper reflection is tinted?

## Guidance

A common dielectric starts near linear F0 of 0.04. Bare copper uses colored F0 and negligible subsurface diffuse. Inspect reflection lighting before brightening a dark metal.

## Applicability and exceptions

A coated surface can need multiple layers. Metalness alone cannot encode every optical interface. Roughness controls directional spread separately.

## Checks

Linear 0.04 encodes to sRGB code 56 of 255. Isolate specular output under a white source while varying base color.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.5.2, 9.9.1 · pp. 321–325, 348–349 · Tables 9.1–9.4

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
