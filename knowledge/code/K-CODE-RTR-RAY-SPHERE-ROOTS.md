---
id: K-CODE-RTR-RAY-SPHERE-ROOTS
title: "Which root is the forward ray-sphere surface hit?"
summary: "Filter the quadratic roots to the query interval. A ray starting inside can hit the exit surface first."
kind: reference
scope: "Ray against sphere surface and solid volume"
keywords: ["ray sphere quadratic roots","ray sphere inside exit","tangent ray sphere hit","ray sphere direction scaling","광선 구 이차식 근","구 내부 광선 출구","광선 구 접선 교차","광선 구 방향 배율"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RAY-PARAMETER-RANGE]
---

# Which root is the forward ray-sphere surface hit?

## Guidance

Use a stable quadratic or project the center onto a unit ray and reject outside the radius. Keep the valid near or far surface parameter.

## Applicability and exceptions

A segment may lie entirely in the solid without crossing its surface. A non-unit direction changes the quadratic coefficient.

## Checks

Compare tangent, center hit, inside exit, sphere behind origin and a hit beyond the maximum t.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.6 · pp. 955–959 · Figs. 22.10–22.11 · Eqs. 22.5–22.9
