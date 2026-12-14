---
id: K-CODE-RTR-REFLECTION-PROBE
title: "Why does an indoor reflection slide across a wall?"
summary: "A local probe must address the apparent hit relative to the capture center."
kind: reference
scope: "Localized environment maps with a sphere or box proxy"
keywords: ["reflection probe","parallax correction","box projection","reflection proxy","반사 프로브","시차 보정","박스 투영","반사 프록시"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ENVIRONMENT-MAP]
---

# Why does an indoor reflection slide across a wall?

## Guidance

Intersect the reflection ray from the shaded point with the proxy, then sample in the direction from the probe center to that hit. Check capture and filtering ages separately.

## Applicability and exceptions

Geometry absent from the proxy can still leak. The correction does not reconstruct hidden surfaces or a different view of a glossy object.

## Checks

For probe center zero, position (1,0,0), ray +Z and wall z=2, the corrected lookup is approximately (0.447,0,0.894).

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.6.1–11.6.2 · pp. 498–503 · Figs. 11.36–11.38

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
