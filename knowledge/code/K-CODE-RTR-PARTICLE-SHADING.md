---
id: K-CODE-RTR-PARTICLE-SHADING
title: "Why can large particles miss small lights and cast shadows at wrong depths?"
summary: "Sparse per-vertex lighting can miss the light and a single opacity layer loses its depth distribution."
kind: reference
scope: "Lit particle quads and translucent particle shadows"
keywords: ["particle lightmap tiles","Fourier opacity mapping","particle transmittance","particle self-shadowing","파티클 라이트맵 타일","푸리에 불투명도 매핑","파티클 투과율","파티클 자기 그림자"]
status: active
checked_at: "2026-12-12"
---

# Why can large particles miss small lights and cast shadows at wrong depths?

## Guidance

Sample lighting within the particle or in a tile. Multiply transmittance along the light path and retain its variation with depth for self-shadowing.

## Applicability and exceptions

A finite Fourier basis can ring near sharp changes. Track simulation, shading and blending costs independently.

## Checks

Two layers with alpha 0.2 and 0.5 transmit 0.4 of the light beyond both layers. A receiver between layers only sees the earlier attenuation.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§13.8.1–13.8.2 · pp. 569–572 · Figs. 13.20–13.21

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
