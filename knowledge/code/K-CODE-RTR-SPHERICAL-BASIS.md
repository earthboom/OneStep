---
id: K-CODE-RTR-SPHERICAL-BASIS
title: "How should directional lighting be compressed?"
summary: "Choose the domain and frequency range before trading coefficient count against reconstruction cost."
kind: reference
scope: "Lighting functions on a sphere or in a tangent hemisphere"
keywords: ["spherical basis","spherical Gaussian","ambient cube","hemispherical basis","radiosity normal mapping","구면 기저","구면 가우시안","앰비언트 큐브","반구 기저","방향성 라이트맵"]
status: active
checked_at: "2026-12-11"
---

# How should directional lighting be compressed?

## Guidance

Store detailed reflections as samples. For smooth lighting compare six axis values, low-order harmonics and fitted Gaussian lobes. For directional lightmaps a three-vector tangent basis can react to a normal map.

## Applicability and exceptions

Sharp lobes can be costly to fit. Interpolate weights with aligned, fixed axes. A hemisphere representation needs a consistent tangent frame.

## Checks

Rotate a narrow source and look for pulsing. For a unit-peak SG at sharpness 2, integrating over the sphere should give about 3.08405.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.3.1–10.3.3 · pp. 393–404 · Figs. 10.17–10.22 · Eqs. 10.16–10.27

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
