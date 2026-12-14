---
id: K-CODE-RTR-FRAME-TIME-AGGREGATION
title: "Why should frame timing analysis start from milliseconds?"
summary: "Calculate aggregate FPS from completed frames divided by elapsed time, and inspect frame-time tails separately."
kind: reference
scope: "Comparable render benchmarks, pacing and latency measurements"
keywords: ["aggregate frame rate","reciprocal FPS averaging","frame deadline miss count","render frame-time percentiles","전체 프레임 처리량","FPS 역수 평균","프레임 마감 초과 건수","렌더 프레임 시간 백분위"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RENDER-TIMELINE]
---

# Why should frame timing analysis start from milliseconds?

## Guidance

Record frame timestamps and use frames divided by wall time. Keep mean, p95/p99, and deadline misses in milliseconds. Control warmup, workload, clocks and display pacing.

## Applicability and exceptions

Presentation synchronization, buffer count and in-flight depth are separate conditions. Nested or overlapping pass times require timeline interpretation before summing.

## Checks

Three frames at 20, 20 and 50 ms take 90 ms for 33.33 FPS; averaging their instantaneous rates yields 40.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.3 · pp. 788–790

[Chapter 18 CPU example](../sources.md#src-rtr4-study-evidence).

[Microsoft, D3D12 Swap Chains](https://learn.microsoft.com/en-us/windows/win32/direct3d12/swap-chains).
