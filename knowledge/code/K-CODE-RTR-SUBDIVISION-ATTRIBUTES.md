---
id: K-CODE-RTR-SUBDIVISION-ATTRIBUTES
title: "How do creases, displacement and UV seams survive subdivision?"
summary: "Use special geometry rules for creases, face-varying rules for UVs, and derivatives of the displaced surface for normals."
kind: reference
scope: "Piecewise-smooth and displaced subdivision surfaces"
keywords: ["semi-sharp crease","displaced subdivision surface","face-varying UV interpolation","displaced surface derivatives","반날카로운 꺾임","변위 서브디비전 곡면","면 코너별 UV 보간","변위 곡면 미분"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-SUBDIVISION-SCHEMES, K-CODE-RTR-TANGENT-SPACE]
---

# How do creases, displacement and UV seams survive subdivision?

## Guidance

Classify sharp edges and choose masks per crease or corner. Keep UV channels separate across chart seams. For scalar displacement use p+d n, and differentiate the displaced surface when the lighting normal needs to follow it.

## Applicability and exceptions

Varying displacement or normals can open a boundary even when base positions agree. Omitting curvature terms is an approximation for small displacement.

## Checks

Compare a smooth corner, tagged crease, checkerboard UV seam and displaced edge at different tessellation levels.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.5.3–17.5.5 · pp. 763–767 · Figs. 17.50–17.52 · Eqs. 17.67–17.70
