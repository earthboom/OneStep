---
id: K-CODE-RTR-MATERIAL-LAYERS
title: "When should a material be layered rather than mask-blended?"
summary: "Track whether light traverses multiple layers at a point or a pixel covers distinct patches."
kind: reference
scope: "Transparent coatings and spatial mixtures of opaque materials"
keywords: ["clear coat","layered materials","material blending","substrate","Beer-Lambert","클리어 코트","층상 재질","재질 혼합","투명 도막","코팅 반사"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-FRESNEL]
---

# When should a material be layered rather than mask-blended?

## Guidance

Account for entry and exit attenuation, separate normals and substrate response for a coat. Use coverage-weighted linear shading results as a reference for adjacent materials.

## Applicability and exceptions

Parameter interpolation is an approximation for nonlinear properties such as roughness. A simple coat may omit multiple reflections.

## Checks

Compare a smooth coating over rough wood with rust next to bare steel. Change only the top normal in the first case and mask coverage in the second.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.12–9.13 · pp. 363–367 · Fig. 9.48

Source review only. The checks above are proposed exercises.
