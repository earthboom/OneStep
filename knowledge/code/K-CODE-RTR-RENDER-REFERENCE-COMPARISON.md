---
id: K-CODE-RTR-RENDER-REFERENCE-COMPARISON
title: "How can a reference render reveal what a real-time approximation loses?"
summary: "Match scene state and output encoding, then compare stable reference images and repeatable motion sequences."
kind: reference
scope: "Reference rendering and quality validation for lighting"
keywords: ["ground truth rendering comparison","path traced reference image","render matched exposure comparison","reference image convergence","그라운드 트루스 렌더 비교","경로 추적 참조 이미지","렌더 노출 일치 비교","참조 이미지 수렴"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-PATH-TRACING, K-CODE-RTR-PIPELINE-BOTTLENECK-TEST]
---

# How can a reference render reveal what a real-time approximation loses?

## Guidance

Use a sufficiently sampled reference with the same camera, assets, materials, illumination, resolution and exposure. Inspect both meaningful crops and time sequences, and record quality alongside frame cost.

## Applicability and exceptions

Reference settings can differ in geometry, materials or transport. Residual reference noise, mismatched tone mapping and randomized effects can mask the tested mechanism.

## Checks

Use a fixed scene and camera path. Repeat the reference with more samples to check stability and test an expected missing path or occluded feature.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §24.1 · pp. 1043–1045 · [Epic Path Tracer](https://dev.epicgames.com/documentation/en-us/unreal-engine/path-tracer-in-unreal-engine)
