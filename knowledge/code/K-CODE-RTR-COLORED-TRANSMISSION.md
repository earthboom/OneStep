---
id: K-CODE-RTR-COLORED-TRANSMISSION
title: "How do colored glass transmission and coverage combine?"
summary: "The background survives both in uncovered pixels and through covered material."
kind: reference
scope: "Partially covered or fully covered colored transmitting surfaces"
keywords: ["colored transmission blend","coverage and transmittance","target transmission color","glass path length","색 투과 합성","커버리지와 투과율","목표 투과색","유리 경로 길이"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-OPTICAL-DEPTH]
---

# How do colored glass transmission and coverage combine?

## Guidance

Use background weight (1-alpha)+alpha*T and premultiply the reflected surface term by alpha. Infer extinction from -log(T)/distance for a reference thickness.

## Applicability and exceptions

Use a positive lower limit or exact-zero transmission handling. For multiple spans sum optical depth over actual material segments.

## Checks

At thickness 4 m target (0.3, 0.7, 0.1) gives approximately (0.301, 0.089, 0.576) inverse meters.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.5.1 · pp. 623–626 · Figs. 14.33–14.35 · Eqs. 14.19–14.25

[Chapter 14 CPU example](../sources.md#src-rtr4-study-evidence).
