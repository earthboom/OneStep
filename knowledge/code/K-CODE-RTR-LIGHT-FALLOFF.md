---
id: K-CODE-RTR-LIGHT-FALLOFF
title: "Why is a plane dim at the edges even with distance falloff disabled?"
summary: "Separate incidence angle, distance and cone factors. A local light direction changes across a plane."
kind: reference
scope: "Direct light from directional, point and spot sources"
keywords: ["directional light","punctual light","point light","spotlight","inverse square falloff","area light","IES profile","방향광","점광원","스포트라이트","거리 감쇠","역제곱 법칙","면광원"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADING]
---

# Why is a plane dim at the edges even with distance falloff disabled?

## Guidance

A directional light has a fixed direction. A point light spreads across an area proportional to squared distance. Spotlights also compare their emission axis with −L, from light to surface. IES profiles can describe measured angular patterns.

## Applicability and exceptions

A finite range window and near-distance clamp alter the ideal curve. An offset added to squared distance has squared length units. An area light illuminates from a range of directions.

## Checks

With incidence fixed and no cutoff or clamp, distances 1, 2 and 4 yield relative strengths 1, 0.25 and 0.0625. Inspect the cosine independently when disabling falloff.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.2 · pp. 109–116 · Figs. 5.5–5.8 · Eqs. 5.9–5.18 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 111

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
