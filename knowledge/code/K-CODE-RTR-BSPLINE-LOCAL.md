---
id: K-CODE-RTR-BSPLINE-LOCAL
title: "Why does a cubic uniform B-spline edit stay local and smooth?"
summary: "Four neighboring controls contribute within a span; regular simple knots share position and derivatives through order two."
kind: reference
scope: "Uniform cubic B-spline curves and bicubic patches"
keywords: ["cubic uniform B-spline","B-spline local support","simple knot continuity","bicubic B-spline patch","균일 3차 B 스플라인","B 스플라인 국소 지지","단순 매듭 연속성","3차 B 스플라인 곡면"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BEZIER-EVAL]
---

# Why does a cubic uniform B-spline edit stay local and smooth?

## Guidance

Combine four cubic basis functions for a curve span; multiply the basis weights along two axes for a bicubic patch. Construct the centered basis by repeated convolution with the box basis.

## Applicability and exceptions

A repeated knot can lower continuity and a basic B-spline does not generally interpolate its controls. Boundary behavior depends on the knot and endpoint convention.

## Checks

Compare the values and first two derivatives obtained from the two neighboring spans at a simple interior knot.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.1.6 and §17.2.6 · pp. 732–734, 749–750 · Figs. 17.15–17.16, 17.33 · Eqs. 17.24–17.28, 17.52

[Chapter 17 CPU example](../sources.md#src-rtr4-study-evidence).
