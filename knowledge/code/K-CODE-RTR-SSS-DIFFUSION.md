---
id: K-CODE-RTR-SSS-DIFFUSION
title: "What should be blurred for screen-space skin diffusion?"
summary: "Filter diffuse illumination using depth, normal and material boundaries while retaining albedo and surface highlights."
kind: reference
scope: "Texture-space and screen-space approximations to surface diffusion"
keywords: ["BSSRDF diffusion","pre-integrated skin shading","texture-space diffusion","screen-space diffusion","피부 조도 확산","사전 적분 피부 셰이딩","텍스처 공간 확산","화면 공간 확산"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-SUBSURFACE]
---

# What should be blurred for screen-space skin diffusion?

## Guidance

Use a material diffusion profile mapped to world distance and projected pixels. Composite the filtered diffuse term with surface material and specular lighting.

## Applicability and exceptions

Texture-space UV density affects radius. Screen-space filtering cannot recover irradiance on hidden surfaces and can cross silhouettes without guides.

## Checks

Keep the camera fixed and inspect irradiance, albedo and specular separately while moving a shadow edge across skin.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§14.6.2–14.6.5 · pp. 634–638 · Figs. 14.43–14.44
