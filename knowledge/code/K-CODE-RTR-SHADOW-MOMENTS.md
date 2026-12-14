---
id: K-CODE-RTR-SHADOW-MOMENTS
title: "Why can a fully blocked receiver brighten under VSM?"
summary: "Filtering two depth moments gives a visibility upper bound that can overestimate light across multiple layers."
kind: reference
scope: "Variance shadow mapping and related filterable representations"
keywords: ["variance shadow map","VSM","light bleeding","ESM","EVSM","moment shadow mapping","분산 그림자 맵","빛 번짐","빛샘","모멘트 그림자 맵","지수 그림자 맵"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADOW-MAP]
---

# Why can a fully blocked receiver brighten under VSM?

## Guidance

Filter depth and squared depth separately. Subtract squared mean from mean square. Beyond the mean, divide variance by variance plus squared distance to the mean.

## Applicability and exceptions

Depth mixtures can leak light. Remapping small estimates also shrinks penumbrae. Exponential shadow maps and exponential variance shadow maps are distinct techniques.

## Checks

For depths 2, 2, 8, 8 the variance is 9. At receiver depth 9 the upper bound is 0.36 even though all four tests are blocked.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.7 · pp. 252–257 · Eqs. 7.7–7.8 · Figs. 7.26–7.28 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 256

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
