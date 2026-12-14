---
id: K-CODE-RTR-ENVIRONMENT-LIGHT
title: "Why does a nearby reflection slide when using a distant environment?"
summary: "A shared environment supplies incoming radiance by direction and drops the receiver position."
kind: reference
scope: "Distant lighting at a shading point"
keywords: ["environment lighting","image based lighting","IBL","local illumination","distant lighting","환경 조명","이미지 기반 조명","국소 조명","원거리 조명","반사 시차"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RADIANCE]
---

# Why does a nearby reflection slide when using a distant environment?

## Guidance

Treat captured lighting as input to local shading even if the capture contains bounced light. Moving the receiver keeps the same lookup for fixed world directions.

## Applicability and exceptions

Near objects, self-reflection and local blockers require positional or visibility information. A higher texture resolution alone cannot restore it.

## Checks

Hold the normal and view direction fixed while translating the receiver near a wall. Compare the distant background and the wall.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.2–10.3, 10.4 · pp. 391–393, 404–406 · Fig. 10.16 · Eqs. 10.14–10.15

Source review only. The checks above are proposed exercises.
