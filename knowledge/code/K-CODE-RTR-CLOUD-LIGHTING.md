---
id: K-CODE-RTR-CLOUD-LIGHTING
title: "Why does a dense cloud look dark like smoke?"
summary: "The cloud interior needs light delivered by paths beyond direct single scattering."
kind: reference
scope: "Heterogeneous cloud density and approximate lighting"
keywords: ["cloud erosion noise","Perlin-Worley cloud","cloud self-shadowing","dual HG phase","cloud scattering octave","구름 침식 노이즈","펄린 월리 구름","구름 자체 그림자","이중 HG 위상","구름 산란 옥타브"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FROXEL-INTEGRATION]
---

# Why does a dense cloud look dark like smoke?

## Guidance

Separate shape and edge erosion, view extinction, sun visibility and forward/backward phase lobes. Add a bounded multiple-scattering approximation where needed.

## Applicability and exceptions

Additional octaves are approximations. Check atmospheric attenuation on the cloud and cloud shadow on the atmosphere separately.

## Checks

Keep density fixed and compare direct-only, shadowed and approximate multiple-scattering passes from each side of the cloud.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.4.2 · pp. 616–623 · Figs. 14.25–14.32 · Eqs. 14.17–14.18
