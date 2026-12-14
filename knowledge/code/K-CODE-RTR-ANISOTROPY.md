---
id: K-CODE-RTR-ANISOTROPY
title: "Why do floor seams blur at a shallow viewing angle?"
summary: "A long narrow footprint needs stronger filtering along its length than across its width."
kind: reference
scope: "Oblique minification of repeating surface textures"
keywords: ["anisotropic filtering","texture footprint","summed area table","EWA filter","grazing angle","이방성 필터링","비등방성 필터링","풋프린트","누적 영역 표","바닥 흐림"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MIPMAP]
---

# Why do floor seams blur at a shallow viewing angle?

## Guidance

A square mip estimate based on the long extent can average unrelated values across the short extent. Approximate the footprint with narrower mip samples distributed along its major direction.

## Applicability and exceptions

An axis-aligned summed-area rectangle can overblur a diagonal footprint. More anisotropic taps have a cost and do not reconstruct missing source detail.

## Checks

Hold the camera and texture fixed. Compare point, trilinear and anisotropic views. Inspect distant seams separately from false bands. The linked illustration uses up to 16 taps on the CPU.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §6.2.2 · pp. 185–189 · Figs. 6.16–6.19 · Eq. 6.3 · [CPU comparison](../sources.md#src-rtr4-study-evidence)

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
