---
id: K-CODE-RTR-CAUSTICS
title: "Why is distorted glass scenery visible but the floor has no caustic?"
summary: "Caustics require following light toward the floor and estimating concentration at the receiver."
kind: reference
scope: "Reflection and transmission causing focused light patterns"
keywords: ["reflective caustics","refractive caustics","caustic photon splatting","water caustic light map","반사 카우스틱","굴절 카우스틱","집광 무늬","수중 카우스틱"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-SCREEN-REFRACTION]
---

# Why is distorted glass scenery visible but the floor has no caustic?

## Guidance

Model a light-space footprint through reflection or refraction, or use an authored projection for a constrained water effect.

## Applicability and exceptions

Camera-side image warping computes a different path. Attenuation and caustic concentration have distinct effects.

## Checks

Hold the camera fixed and move the light. Observe the spot on a diffuse receiver and the view through the glass separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.5.3 · pp. 630–632 · Figs. 14.39–14.41
