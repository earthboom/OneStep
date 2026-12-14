---
id: K-CODE-RTR-OPAQUE-OVERDRAW-ORDER
title: "Why does opaque depth complexity differ from actual overdraw?"
summary: "Front-to-back ordering or a depth prepass can reject covered fragments before expensive shading."
kind: reference
scope: "Opaque draw ordering, Early-Z and depth prepass tradeoffs"
keywords: ["opaque depth complexity","front-to-back sorting","depth prepass tradeoff","harmonic overdraw model","불투명 깊이 복잡도","가까운 순 정렬","깊이 프리패스 비용","조화합 오버드로 모형"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-EARLY-Z, K-CODE-RTR-DRAW-BATCH-COST]
---

# Why does opaque depth complexity differ from actual overdraw?

## Guidance

Measure coverage independently of depth-test passes and actual shader invocations. Test front-to-back sorting, coarse depth bins, a full depth prepass or large occluders.

## Applicability and exceptions

A depth prepass adds geometry and submission work. Material changes can compete with depth ordering. Blending, discard, depth output and tile hardware affect the result.

## Checks

With four distinct depths covering the same opaque pixel, counts are 1 near-first, 4 far-first and a mean of 2.0833 over all orders in the ideal depth-test model.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.4.5 · pp. 800–804 · Figs. 18.5–18.6 · Eqs. 18.1–18.2

[Chapter 18 CPU example](../sources.md#src-rtr4-study-evidence).
