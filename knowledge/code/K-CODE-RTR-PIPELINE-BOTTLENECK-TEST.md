---
id: K-CODE-RTR-PIPELINE-BOTTLENECK-TEST
title: "How can an A/B test locate a frame's limiting work?"
summary: "Change one workload dimension while preserving the scene and check which activity and frame interval move."
kind: reference
scope: "Application, geometry, raster, pixel and output-merger bottleneck experiments"
keywords: ["render bottleneck isolation","resolution scaling test","vertex fetch stride test","output merger bandwidth test","렌더링 병목 분리","렌더 해상도 비교 실험","정점 읽기 스트라이드 실험","출력 병합 대역폭 실험"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RENDER-TIMELINE]
---

# How can an A/B test locate a frame's limiting work?

## Guidance

Separate CPU submission and waits, vertex fetch and shader work, triangle setup, pixel shader and texture cost, and output bandwidth. Reduce an adjustable load first, then retest after the bottleneck moves.

## Applicability and exceptions

Lower resolution changes several stages and can change LOD. Increasing a shader's cost can create a new bottleneck. Keep test work observable to avoid compiler removal.

## Checks

In the ideal overlap model, CPU 24/GPU 16 ms gives a 24 ms interval. GPU 10 still gives 24 ms; CPU 12 with GPU 16 gives 16 ms.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · Introduction to chapter 18 and §18.2 · pp. 783–784, 786–788

[Chapter 18 CPU example](../sources.md#src-rtr4-study-evidence).
