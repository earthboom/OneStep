---
id: K-CODE-RTR-CURVE-JOIN-TIME
title: "Why can a smooth animation path jump in speed at a join?"
summary: "Matching tangent directions provides G1; matching derivatives after scaling by segment duration gives time-domain C1."
kind: reference
scope: "Piecewise curves for camera motion and keyframed positions"
keywords: ["G1 C1 continuity","segment duration derivative","Bézier speed discontinuity","time normalized spline tangent","G1 C1 연속성","구간 지속 시간 미분","베지어 속도 불연속","시간 정규화 스플라인 접선"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BEZIER-EVAL]
---

# Why can a smooth animation path jump in speed at a join?

## Guidance

Normalize each segment to a local parameter, then divide its endpoint derivative by segment duration. For a cubic the local derivative is three times the adjacent control-point difference.

## Applicability and exceptions

C1 at joins permits speed variations inside segments. Use distance-to-parameter mapping if constant speed is required. A zero endpoint derivative does not determine a tangent direction by itself.

## Checks

With equal unit handle lengths and durations 1 and 2, the join speeds are 3 and 1.5. Doubling the second handle gives 3 on both sides.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.1.3 · pp. 726–729 · Fig. 17.10 · Eqs. 17.14–17.16

[Chapter 17 CPU example](../sources.md#src-rtr4-study-evidence).

[Author corrigenda, p. 727](https://www.realtimerendering.com/corrigenda.html).
