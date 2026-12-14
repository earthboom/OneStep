---
id: K-CODE-RTR-SUBDIVISION-CURVE
title: "Which subdivision curves pass through their original points?"
summary: "Interpolating rules retain existing points; approximating rules replace or move them."
kind: reference
scope: "Chaikin, four-point and spline refinement of closed and open curves"
keywords: ["Chaikin corner cutting","four-point subdivision curve","interpolating subdivision","limit curve endpoints","차이킨 모서리 자르기","4점 서브디비전 곡선","보간형 서브디비전","극한 곡선 끝점"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BSPLINE-LOCAL]
---

# Which subdivision curves pass through their original points?

## Guidance

In Chaikin place new points a quarter and three quarters along each edge and discard the old ones. The four-point method keeps the old points and inserts neighbors using a four-point stencil.

## Applicability and exceptions

Open curves need endpoint rules. The four-point stencil includes negative weights and can extend outside the control hull.

## Checks

Refine the same polygon twice with both schemes. Check whether every original point remains and compare the behavior at an open endpoint.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.4 · pp. 753–756 · Figs. 17.38–17.40 · Eqs. 17.58–17.60
