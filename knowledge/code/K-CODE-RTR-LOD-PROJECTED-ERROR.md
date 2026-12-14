---
id: K-CODE-RTR-LOD-PROJECTED-ERROR
title: "How does screen-space error choose a mesh LOD?"
summary: "Project the LOD's geometric deviation into pixels and choose the cheapest representation within the visible error budget."
kind: reference
scope: "Perspective LOD and estimated rendering-time budgets"
keywords: ["LOD screen-space error","projected bounds pixel coverage","projected geometric deviation","time-critical LOD budget","LOD 화면 공간 오차","경계 투영 픽셀 점유율","기하 편차의 픽셀 투영","프레임 시간 예산 LOD"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PROJECTION, K-CODE-RTR-MESH-QEM]
---

# How does screen-space error choose a mesh LOD?

## Guidance

Use a geometric bound per LOD and camera focal length in pixels. Treat screen coverage and simplification error as different metrics. For a frame budget, compare estimated costs and benefits across visible objects.

## Applicability and exceptions

FOV, resolution, off-axis depth and near-plane behavior affect the bound. A distance cutoff alone does not account for differences in physical size. Estimated costs need profiling.

## Checks

A 0.20-unit error at distance 100/200 with 1920 horizontal pixels and a 90-degree FOV projects to about 1.92/0.96 px.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.9.2–19.9.3 and §19.10.4 · pp. 860–866, 874–875 · Figs. 19.34, 19.37–19.38 · Eqs. 19.6–19.10

[Chapter 19 CPU example](../sources.md#src-rtr4-study-evidence).

[Author corrigenda p. 862](https://www.realtimerendering.com/corrigenda.html).
