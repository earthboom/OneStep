---
id: K-CODE-RTR-SH-RINGING
title: "Why does SH lighting produce dark-side blotches?"
summary: "Truncating a sharp angular signal can create oscillations and negative reconstructed values."
kind: reference
scope: "Low-order SH reconstruction before display clamping"
keywords: ["SH ringing","Gibbs phenomenon","windowing","negative irradiance","SH artifacts","링잉","깁스 현상","윈도잉","음수 방사조도","그늘 얼룩"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SH-IRRADIANCE]
---

# Why does SH lighting produce dark-side blotches?

## Guidance

Inspect the signed reconstruction, compare against a full cosine integral and try damping upper bands or separating bright direct sources.

## Applicability and exceptions

Clamping only hides negative samples. Windowing can blur useful directional contrast. Check for missing occlusion as a separate cause.

## Checks

For a unit clamped cosine at cosine −0.5 the exact value is zero and the three-band reconstruction is −0.0390625.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.3.2, 10.6.1 · pp. 401, 428–429 · Figs. 10.43–10.44

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
