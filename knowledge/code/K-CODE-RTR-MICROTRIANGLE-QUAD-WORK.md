---
id: K-CODE-RTR-MICROTRIANGLE-QUAD-WORK
title: "Why can the same number of output pixels require different quad work?"
summary: "Count quads per primitive; boundary helper lanes add work when triangles cover few samples in each quad."
kind: reference
scope: "Small triangles, helper lanes and fixed pixel coverage"
keywords: ["microtriangle quad overshading","per primitive quad count","one pixel triangle helper lanes","same coverage different shader work","마이크로 삼각형 쿼드 과잉 셰이딩","프리미티브별 쿼드 수","한 픽셀 삼각형 헬퍼 레인","같은 커버리지 다른 셰이딩 비용"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-QUADS, K-CODE-RTR-RASTER-EDGE-RULE]
---

# Why can the same number of output pixels require different quad work?

## Guidance

Separate triangle setup count, covered samples, primitive-local quads and committed outputs. Inspect triangle screen size when geometry detail unexpectedly raises pixel work.

## Applicability and exceptions

The model counts four lanes per covered quad. Actual execution, coarse shading and hardware optimizations depend on shader and device.

## Checks

The CPU model produces 20 versus 64 quads for the same 64 samples. A GPU benchmark should separately measure raster and pixel time.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.1 · pp. 993–998 · Fig. 23.1 · §23.2, p. 1004 · [CPU check](../sources.md#src-rtr4-study-evidence)
