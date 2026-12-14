---
id: K-CODE-RTR-GPU-PEAK-RATE-LIMITS
title: "What does peak TFLOPS leave out of a rendering performance estimate?"
summary: "Treat peak FMA throughput as an arithmetic ceiling and locate the actual geometry, shader, texture, output or memory limiter."
kind: reference
scope: "Pascal and Vega example throughput and work distribution"
keywords: ["GPU peak FMA TFLOPS","Pascal TPC GPC raster ROP","Vega DSBR scalar vector registers","GPU unit throughput bottleneck","GPU FMA 최고 TFLOPS","파스칼 래스터 ROP 병목","베가 DSBR 스칼라 벡터","GPU 처리 유닛 병목"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-GPU-PARALLEL-SORT, K-CODE-RTR-OCCUPANCY-REGISTER-BUDGET]
---

# What does peak TFLOPS leave out of a rendering performance estimate?

## Guidance

Read the conditions of the peak rate, including units, active lanes, instruction mix and frequency. Profile resize, shader and geometry changes to isolate the pass limiter.

## Applicability and exceptions

ROP throughput, memory compression, cache hit rates, and transfer traffic vary with the workload. Product values from historical case studies are scoped to those models.

## Checks

Recompute the GTX 1080 FMA peak and raw memory bandwidth. Compare real render-pass metrics without using TFLOPS as the frame-rate prediction.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.10.2–23.10.3 · pp. 1029–1039 · Figs. 23.24–23.30 · Eqs. 23.16–23.17
