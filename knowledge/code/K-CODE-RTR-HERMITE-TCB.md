---
id: K-CODE-RTR-HERMITE-TCB
title: "How do keyframe tangents shape a cubic Hermite segment?"
summary: "Use endpoints and tangent vectors as inputs; Kochanek–Bartels computes distinct tangents from neighboring chords."
kind: reference
scope: "Cubic keyframe paths and animation guide curves"
keywords: ["cubic Hermite interpolation","Kochanek-Bartels spline","TCB spline tangents","Catmull-Rom default tangents","3차 에르미트 보간","코하넥 바텔스 스플라인","TCB 접선","캣멀 롬 기본 접선"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-CURVE-JOIN-TIME]
---

# How do keyframe tangents shape a cubic Hermite segment?

## Guidance

Use the two endpoint derivatives to control direction and strength. Tension scales the tangents, bias weights neighboring chords, and continuity can make the incoming and outgoing vectors differ.

## Applicability and exceptions

Uniform-time formulas need adjustment for unequally spaced keys. Long or heavily biased tangents can overshoot.

## Checks

Convert a Hermite segment to cubic Bézier using P0 + m0/3 and P1 − m1/3 as internal controls. Check that endpoint derivatives and positions match.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.1.4–17.1.5 · pp. 729–732 · Figs. 17.11–17.14 · Eqs. 17.17–17.23
