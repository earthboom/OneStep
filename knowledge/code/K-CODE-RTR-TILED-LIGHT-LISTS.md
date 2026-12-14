---
id: K-CODE-RTR-TILED-LIGHT-LISTS
title: "How does a tile share light work between pixels?"
summary: "Build a conservative list per screen tile and read it once per shading invocation."
kind: reference
scope: "Tiled forward and deferred light classification"
keywords: ["tiled shading light list","Forward+ light culling","tile frustum overlap","tile depth reduction","타일드 셰이딩 조명 목록","포워드 플러스 조명 컬링","타일 절두체 교차","타일 깊이 리덕션"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DEFERRED-LIGHT-VOLUME, K-CODE-RTR-COMPUTE]
---

# How does a tile share light work between pixels?

## Guidance

Intersect light volumes with tile frusta. Reduce visible depths to tile min and max when available. Deferred tiles read the surface data for a light loop, and Forward+ runs the light loop during geometry shading.

## Applicability and exceptions

A frustum plane test can retain lights near corners, and broad depth ranges can retain lights in empty space. An opaque depth clamp requires separate handling for transparent receivers.

## Checks

Visualize list lengths and compare against all-lights shading. Profile depth reduction, list build and shading independently while varying light count and tile size.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.3 · pp. 892–898 · Figs. 20.6–20.8
