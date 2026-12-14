---
id: K-CODE-RTR-TONE-MAPPING
title: "Where did the pattern in a bright wall disappear?"
summary: "Find the first pass that collapses distinct scene values to the same output."
kind: reference
scope: "Nonnegative neutral scene values mapped to an SDR display"
keywords: ["tone mapping","Reinhard","filmic curve","highlight clipping","tone reproduction","ACES","톤 매핑","라인하르트","필름 곡선","하이라이트 손실","흰색 날림"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-IMAGE-STATE]
---

# Where did the pattern in a bright wall disappear?

## Guidance

Compare hard clipping with x/(1+x) at fixed exposure, then encode both to sRGB. Inspect midtones and highlight contrast. Nonlinear transforms also change the result of averaging.

## Applicability and exceptions

The simple curve illustrates roll-off. Real color transforms can change hue with independent channel mapping or require gamut mapping after luminance scaling.

## Checks

Inputs 4 and 2 clip to codes 255 and 255. The simple Reinhard curve followed by sRGB gives 231 and 213.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.2.2 · pp. 283–288 · Figs. 8.13–8.15 · [Reinhard example](https://learnopengl.com/Advanced-Lighting/HDR)

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
