---
id: K-CODE-RTR-BEZIER-EVAL
title: "How do you evaluate and split a Bézier curve without changing its shape?"
summary: "Evaluate its control points with Bernstein weights or use de Casteljau to obtain exact subcurves."
kind: reference
scope: "Polynomial and rational Bézier curves for animation and geometry"
keywords: ["de Casteljau","Bernstein basis","rational Bézier arc","Bézier convex hull","드 카스텔조","Bernstein 기저","유리 베지어 원호","베지어 볼록 껍질"]
status: active
checked_at: "2026-12-12"
---

# How do you evaluate and split a Bézier curve without changing its shape?

## Guidance

Repeat affine interpolation between neighboring points. The two boundaries of the de Casteljau rows form control points for the left and right subcurves.

## Applicability and exceptions

Nonnegative basis weights on the ordinary parameter interval keep a polynomial curve inside its control hull. Rational curves also divide by a weighted sum; handle a vanishing denominator.

## Checks

Compare the two evaluators over the domain. A rational quadratic with points (1,0), (1,1), (0,1) and weights 1, sqrt(0.5), 1 yields a unit quarter circle.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.1.1 and §17.6.2 · pp. 720–725, 774–775 · Figs. 17.3–17.7, 17.62 · Eqs. 17.1–17.12

[Chapter 17 CPU example](../sources.md#src-rtr4-study-evidence).
