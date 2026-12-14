---
id: K-CODE-RTR-SHADOW-VOLUME
title: "When does stencil shadow counting fail?"
summary: "Count signed volume crossings from a known outside point and close the volume for z-fail."
kind: reference
scope: "Opaque hard shadows from extruded silhouettes"
keywords: ["shadow volume","z-pass","z-fail","stencil shadow","volume cap","그림자 볼륨","스텐실 그림자","볼륨 닫기","진입 횟수","깊이 실패"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-VISIBILITY]
---

# When does stencil shadow counting fail?

## Guidance

For z-pass, count front faces positively and back faces negatively before the visible surface. For z-fail, reverse the signs and count behind it. Illuminate where the total is zero.

## Applicability and exceptions

Near clipping can lose the entry crossing. Z-fail needs caps. Silhouette extrusion reduces geometry but screen coverage can still fluctuate sharply.

## Checks

Figure 7.8 gives A = 0, B = 2 and C = −1 + 1 + 1 = 1. Inspect the caps while moving inside the volume.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.3 · pp. 230–233 · Figs. 7.7–7.9

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
