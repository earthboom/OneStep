---
id: K-CODE-RTR-COLOR-GRADING
title: "Why does the same color grade change the sky differently?"
summary: "Declare the grade’s image state and match the LUT input mapping to its bake."
kind: reference
scope: "Pointwise color transforms in a three-dimensional lookup table"
keywords: ["color grading","3D LUT","identity LUT","LUT shaper","pre-tone grading","색 보정","컬러 그레이딩","3차원 룩업 테이블","항등 LUT","보정 순서"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-TONE-MAPPING]
---

# Why does the same color grade change the sky differently?

## Guidance

Treat RGB as coordinates. Check an identity LUT, map the chosen HDR range into the lookup domain and preview through the intended output. Apply any baked tone curve only once.

## Applicability and exceptions

A color-only table cannot encode spatial blur or a position-dependent vignette. Its resolution and interpolation limit accuracy.

## Checks

With T(x)=x/(1+x), grading 4 by 0.25 before T gives 0.5. Applying the same multiplier after T gives 0.2. A 32-cubed table has 32768 entries.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.2.3 · pp. 289–290 · Fig. 8.16

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
