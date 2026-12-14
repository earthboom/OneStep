---
id: K-CODE-RTR-PATH-TRACING
title: "Will tracing more paths fix the error?"
summary: "More independent samples reduce sampling noise while a missing class of paths produces systematic error."
kind: reference
scope: "Monte Carlo lighting and hybrid renderers"
keywords: ["path tracing","ray casting","ray tracing","BVH","SVGF","variance","경로 추적","광선 추적","분산","잡음 제거","하이브리드 렌더링"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RENDERING-EQUATION]
---

# Will tracing more paths fix the error?

## Guidance

Separate intersection queries, path sampling, shading and denoising. BVH traversal accelerates intersection tests. Importance sampling targets large contributions with probability correction.

## Applicability and exceptions

Temporal filtering can conceal noise and introduce trails. A static image alone does not establish motion stability.

## Checks

Freeze the scene and vary sample count, then move the camera and inspect newly revealed areas with filtering on and off.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.2.2, 11.7 · pp. 443–445, 509–512 · Figs. 11.5–11.6, 11.42

Source review only. The checks above are proposed exercises.
