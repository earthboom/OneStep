---
id: K-CODE-RTR-DEPTH-HEIGHT-FOG
title: "Which distance should drive depth or height fog?"
summary: "Use the distance through the active medium before the first opaque surface."
kind: reference
scope: "Uniform, height-dependent and localized fog"
keywords: ["height fog integration","exponential depth fog","local fog interval","fog depth reconstruction","높이 안개 적분","지수 깊이 안개","국소 안개 구간","안개 깊이 복원"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-OPTICAL-DEPTH]
---

# Which distance should drive depth or height fog?

## Guidance

Reconstruct linear camera-space position as needed. Clip the ray interval to the fog volume, camera and first hit. Evaluate exponential transmission or a specified artistic ramp.

## Applicability and exceptions

Perspective buffer values are nonlinear. View-axis depth and length along an oblique ray differ.

## Checks

Compare rays through a box from outside and from inside, then insert a wall halfway across it.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.2.1 · pp. 600–602 · Figs. 14.11–14.12 · Eqs. 14.12–14.14
