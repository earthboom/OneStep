---
id: K-CODE-RTR-TEXTURE-SPACE-SHADING
title: "When can shaded texels be shared across visibility samples or frames?"
summary: "Shade in surface or UV space and reuse while the object's shaded footprint and inputs remain valid."
kind: reference
scope: "Decoupled visibility, shading rate and temporal reuse"
keywords: ["object space shading","texture space shading rate","decoupled shading samples","temporal texel shading reuse","물체 공간 셰이딩","텍스처 공간 셰이딩 빈도","가시성과 셰이딩 샘플 분리","텍셀 셰이딩 시간 재사용"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VISIBILITY-BUFFER, K-CODE-RTR-MSAA]
---

# When can shaded texels be shared across visibility samples or frames?

## Guidance

Map visible samples to a surface chart or an independent shading grid. Pick a rate from screen coverage and signal variation. Retain texel colors for stable areas across time or lens samples.

## Applicability and exceptions

View-dependent highlights, moving shadows, deformation and variant texel density limit reuse. Chart seams and shading hidden surfaces can offset the savings.

## Checks

Compare static diffuse shading, moving specular highlights and moving shadows at multiple chart rates. Measure error together with shading-cache updates, resampling, and raster work.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.6 · pp. 908–913 · Figs. 20.13–20.15
