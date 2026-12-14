---
id: K-CODE-RTR-RENDER-CPU-LOCALITY
title: "When can changing data layout lower a render-thread cost?"
summary: "Match memory layout to the hot loop and measure time, cache behavior and allocations together."
kind: reference
scope: "CPU-side scene traversal, culling and draw preparation"
keywords: ["render data locality","AoS SoA AoSoA","pointer chasing rendering","frame scratch allocation","렌더링 데이터 지역성","AoS SoA 자료 배치","렌더 포인터 추적 비용","프레임 임시 메모리 할당"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PIPELINE-BOTTLENECK-TEST]
---

# When can changing data layout lower a render-thread cost?

## Guidance

Read nearby records together and keep frequently reused fields available. Compare array-of-structures, structure-of-arrays or blocked layouts and consider frame scratch reuse.

## Applicability and exceptions

Packing for one access pattern can hurt another; padding adds footprint. Managed runtimes and retained pools may trade fewer allocations for other costs.

## Checks

Compare a position-only cull loop and a multi-attribute submission loop on the same scene. Record cache misses, elapsed time and retained allocation size.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.4.1 · pp. 790–793 · Fig. 18.1
