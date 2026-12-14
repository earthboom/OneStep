---
id: K-CODE-RTR-SHADING
title: "Why does the highlight move while a matte patch stays equally bright?"
summary: "At a fixed point the Lambert cosine depends on light and normal. The example highlight also depends on the eye."
kind: reference
scope: "Unit vectors in a common space for one-sided direct shading"
keywords: ["Gooch shading","Lambertian shading","N dot L","view vector","reflect","specular highlight","구치 셰이딩","램버트 셰이딩","셰이딩 모델","시선 방향","반사 벡터","하이라이트"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-NORMAL-MATRIX]
---

# Why does the highlight move while a matte patch stays equally bright?

## Guidance

Point L and V from surface to light and eye. Lambert uses max(0,N·L). The first Gooch example maps (N·L + 1)/2 to a cool-to-warm blend and uses reflect(−L,N)·V for its highlight.

## Applicability and exceptions

Hold the same surface point, lighting and visibility fixed. Other shading models may have different view dependence. Add a shared unlit term once across lights.

## Checks

At 60 degrees the Lambert cosine is 0.5. At 90 degrees it is zero while the Gooch blend weight is 0.5. The example highlight rises from zero to one as R·V goes from 0.97 to 0.98.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§5.1–5.2 · pp. 103–109 · Figs. 5.2–5.4 · Eqs. 5.1–5.8 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 108

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
