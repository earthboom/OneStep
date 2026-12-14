---
id: K-CODE-RTR-MIPMAP
title: "Why does a distant texture shimmer or darken?"
summary: "Estimate texels per screen pixel from UV gradients and inspect the filtering used to build each mip."
kind: reference
scope: "Prefiltered 2D texture pyramids and implicit pixel derivatives"
keywords: ["mipmap","mip chain","texture LOD","LOD bias","trilinear filtering","texture gradient","minification","밉맵","밉 체인","삼중선형 보간","트라이리니어","LOD 바이어스","텍스처 축소"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-QUADS]
---

# Why does a distant texture shimmer or darken?

## Guidance

Use smaller filtered levels for larger footprints. Trilinear sampling blends bilinear results in adjacent levels. Positive LOD bias favors coarser levels. Filter sRGB colors in linear light before re-encoding.

## Applicability and exceptions

A nonuniform branch can invalidate implicit derivatives. Compute gradients before divergence when needed. Normals, roughness and cutout alpha require checks specific to their use.

## Checks

Inspect individual mip brightness and compare motion at fixed bias. A complete 256² to 1² chain contains 87,381 texels across nine levels before padding.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §6.2.2 · pp. 182–186 · Figs. 6.13–6.16

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
