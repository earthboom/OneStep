---
id: K-CODE-RTR-HYBRID-EFFECT-CHOICE
title: "When should a real-time renderer trace rays for one effect?"
summary: "Choose a visibility or lighting method per effect under the target frame budget, including scene update and reconstruction cost."
kind: reference
scope: "Hybrid rasterization and ray tracing decisions"
keywords: ["hybrid primary visibility","ray traced effects budget","ray tracing fallback comparison","acceleration and denoiser cost","하이브리드 주 가시성","광선 추적 효과 예산","광선 추적 대체 경로 비교","가속 구조와 디노이저 비용"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-PATH-TRACING, K-CODE-RTR-HARDWARE-RT-WORK]
---

# When should a real-time renderer trace rays for one effect?

## Guidance

Keep a primary visibility path that fits the scene, then choose shadow, reflection and indirect-light methods separately. Include acceleration structure work, trace, hit shading, reconstruction and fallback in the comparison.

## Applicability and exceptions

A ray count from a demo is scoped to its effects and scene. Screen-space, hardware or software tracing can require different scene representations and support different geometry.

## Checks

Compare close and off-screen reflectors under the same camera path, report phase times, and evaluate unsupported geometry and low settings.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §24.1 · pp. 1043–1045 · Figs. 24.2–24.3 · [DXR specification](https://microsoft.github.io/DirectX-Specs/d3d/Raytracing.html)
