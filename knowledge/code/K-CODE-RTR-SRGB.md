---
id: K-CODE-RTR-SRGB
title: "Why is a half-covered white pixel near 188 instead of 128?"
summary: "Average light in linear space and encode the result once for an eight-bit sRGB output."
kind: reference
scope: "SDR sRGB color data with normalized linear black and white endpoints"
keywords: ["sRGB","linear light","gamma correction","display encoding","EOTF","OETF","roping","선형 색 공간","감마 보정","디스플레이 인코딩","로핑","중간 밝기"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-COVERAGE]
---

# Why is a half-covered white pixel near 188 instead of 128?

## Guidance

Decode encoded RGB before lighting, filtering or blending in linear light. Encode for display after the relevant linear operations. The exact sRGB curve has a linear toe and a power segment.

## Applicability and exceptions

Check automatic format conversions before adding shader conversions. Alpha and non-color data do not use this RGB transfer. Tone mapping and HDR display transfers have separate roles.

## Checks

Linear 0.5 encodes to about 0.73536 or code 188. Encoded 0.5 decodes to about 0.214. Compare both endpoints and the intermediate values in the chapter chart.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.6 · pp. 160–166 · Figs. 5.39–5.42 · Eqs. 5.30–5.34

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
