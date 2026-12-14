---
id: K-CODE-RTR-ANISOTROPIC-BRDF
title: "Does an elongated highlight prove anisotropy?"
summary: "Rotate only the material frame, then equalize the two roughness axes to isolate directional reflection."
kind: reference
scope: "Anisotropic microfacets with a normal-mapped tangent frame"
keywords: ["anisotropic BRDF","brushed metal","tangent map","anisotropic GGX","이방성 재질","연마 금속","접선 맵","방향성 광택"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-TANGENT-SPACE]
---

# Does an elongated highlight prove anisotropy?

## Guidance

Orthogonalize tangent and bitangent after perturbing the normal. Use both axes in the distribution and visibility calculations.

## Applicability and exceptions

Grazing projection can stretch an isotropic highlight. A scalar angle can interpolate badly at a full turn. Texture filtering anisotropy is a separate effect.

## Checks

Keep the geometry, camera and light fixed. Equal directional widths should recover the isotropic model under frame rotation.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.3, 9.6, 9.8.1 · pp. 310–311, 328–329, 338, 343–346 · Figs. 9.26, 9.35, 9.38 · Eqs. 9.48–9.55

Source review only. The checks above are proposed exercises.
