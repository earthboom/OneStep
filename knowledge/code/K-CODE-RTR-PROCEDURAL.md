---
id: K-CODE-RTR-PROCEDURAL
title: "Why does a procedural material sparkle at a distance?"
summary: "Fade out frequencies too fine for the pixel and inspect which shading parameter the function controls."
kind: reference
scope: "Procedural patterns and material inputs at varying screen scales"
keywords: ["procedural texture","noise octave","turbulence","cellular texture","material mapping","roughness map","절차적 텍스처","노이즈 옥타브","셀룰러 텍스처","재질 매핑","거칠기 맵"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RESAMPLING]
---

# Why does a procedural material sparkle at a distance?

## Guidance

A weighted stack of noise octaves adds successively finer detail. Use the pixel footprint to reduce unresolved layers. A 3D function can follow solid material structure. A cellular texture uses distances to feature points.

## Applicability and exceptions

A directly evaluated function may have no prefiltered images. Filtering inputs such as roughness need not produce the average shaded result. Separate computation cost from texture bandwidth.

## Checks

Disable fine octaves one at a time while moving the camera. Visualize the generated scalar independently from the lit material to distinguish pattern aliasing from specular aliasing.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§6.3–6.5 · pp. 198–201 · Figs. 6.24–6.25

Source review only. The checks above are proposed exercises.
