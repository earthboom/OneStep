---
id: K-CODE-RTR-CASCADES
title: "How can the same texel budget sharpen a nearby fence?"
summary: "Partition camera depth, fit light maps to each interval and stabilize their grids during motion."
kind: reference
scope: "Directional shadows over a wide camera frustum"
keywords: ["CSM","PSSM","SDSM","cascaded shadow maps","perspective aliasing","projective aliasing","shimmer","캐스케이드","그림자 떨림","원근 앨리어싱","투영 앨리어싱","분할 경계"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADOW-MAP]
---

# How can the same texel budget sharpen a nearby fence?

## Guidance

Split with planes perpendicular to the view direction. Allocate smaller world regions to nearby maps. Consider observed depth bounds, overlap transitions and stable world texel alignment.

## Applicability and exceptions

Tight bounds from the previous frame can miss sudden arrivals. Grazing light, split seams and temporal shimmer have different causes.

## Checks

Three logarithmic intervals from 1 to 1000 have boundaries 1, 10, 100, 1000. Four 1024² maps match the texel count of one 2048² map. Compare draw costs separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.4.1 · pp. 239–247 · Eq. 7.5 · Figs. 7.15–7.21 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 242

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
