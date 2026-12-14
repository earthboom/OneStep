---
id: K-CODE-RTR-TANGENT-SPACE
title: "Why does a mirrored normal map invert a raised feature?"
summary: "Decode normal data in the expected space and check tangent frame handedness across mirrored UVs."
kind: reference
scope: "Tangent-space shading normals from encoded vectors or height differences"
keywords: ["tangent space","TBN","normal mapping","bump mapping","mirrored UV","tangent handedness","height gradient","접선 공간","탄젠트 공간","법선 맵","노멀맵","범프 매핑","미러 UV","높이 기울기"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-NORMAL-MATRIX]
---

# Why does a mirrored normal map invert a raised feature?

## Guidance

T and B follow texture axes and N follows the base normal. Match the bake and runtime basis, including the sign needed to reconstruct a missing axis. Keep vectors in the same space for lighting. A height gradient gives the unnormalized normal (−hx,−hy,1).

## Applicability and exceptions

Do not apply sRGB decoding to vector data. Transpose reverses an orthonormal basis. Reconstructing Z from XY assumes unit length and a known hemisphere. Shading normals leave geometry unchanged.

## Checks

Use a flat normal and then a slope only along Y. For hx = 0 and hy = 1 the normalized result is approximately (0,−0.707,0.707). Compare both sides of the mirror under moving light.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§6.2.6, 6.7 · pp. 195–196, 208–214 · Figs. 6.22, 6.32–6.36 · Eqs. 6.4, 6.13–6.16 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 214

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
