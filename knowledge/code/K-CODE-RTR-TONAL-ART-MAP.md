---
id: K-CODE-RTR-TONAL-ART-MAP
title: "How do tonal art maps keep hatching attached and coherent?"
summary: "Anchor strokes on the surface and share stroke patterns across tones and mip levels."
kind: reference
scope: "Surface hatching under changes in lighting, motion and scale"
keywords: ["tonal art map","hatching mipmaps","shower door effect","principal curvature hatching","톤 아트 맵","해칭 밉맵","샤워 도어 효과","주곡률 방향 해칭"]
status: active
checked_at: "2026-12-12"
---

# How do tonal art maps keep hatching attached and coherent?

## Guidance

Add strokes as tone darkens and design mip levels with common strokes so density and stroke identity survive interpolation. For curvature cues, orient hatching along surface principal directions.

## Applicability and exceptions

Viewport-locked patterns can slide over moving models. Raw surface textures stay attached but can become too thick or blur as projected size changes.

## Checks

Translate the camera sideways, change distance, and then change lighting separately. Inspect surface attachment, screen stroke density, and transitions between tones.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.3 · pp. 669–673 · Figs. 15.20–15.23
