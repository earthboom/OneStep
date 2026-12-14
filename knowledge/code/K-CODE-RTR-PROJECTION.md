---
id: K-CODE-RTR-PROJECTION
title: "How can apparent size reveal a projection mismatch?"
summary: "Compare two equal objects at different axial distances, then check field of view and viewport aspect."
kind: reference
scope: "Orthographic and perspective camera framing with fixed projection settings"
keywords: ["field of view","FOV","aspect ratio","projection matrix","asymmetric frustum","orthographic size","시야각","화면비","투영 행렬","비대칭 절두체","직교 크기"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-CLIPPING]
---

# How can apparent size reveal a projection mismatch?

## Guidance

Perspective division makes the projected width of a front-facing object scale inversely with its axial distance. An orthographic box preserves that width while retaining depth for visibility.

## Applicability and exceptions

Record the camera forward axis, signed coordinates versus plane distances, NDC range and whether the supplied FOV is vertical or horizontal. Stereo views may use asymmetric frusta.

## Checks

Double the axial distance with fixed settings. Expect half the perspective width and the same orthographic width. Check a centered front-facing circle after resizing the viewport.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.7 · pp. 92–99 · Figs. 4.17–4.20 · Eqs. 4.62–4.76

Source review only. The checks above are proposed exercises.
