---
id: K-CODE-RTR-RENDER-JOB-GRAPH
title: "When do smaller rendering jobs speed up a CPU frame?"
summary: "Split work at real data dependencies and balance scheduler overhead against load imbalance."
kind: reference
scope: "Frame job dependencies, worker pools and CPU render task granularity"
keywords: ["render job graph","job scheduling granularity","static dynamic work assignment","frame dependency critical path","렌더 작업 그래프","작업 스케줄링 입도","정적 동적 작업 할당","프레임 의존 임계 경로"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FRAME-PIPELINE-LATENCY]
---

# When do smaller rendering jobs speed up a CPU frame?

## Guidance

Define each job's inputs and outputs and schedule it after its prerequisites. Use static partitions when balanced and a work pool for varying costs.

## Applicability and exceptions

Very small jobs raise queue and synchronization overhead. A few oversized jobs leave workers idle. Parallel execution must preserve ownership and order for shared outputs.

## Checks

Capture queue waits, worker activity and the last dependency to finish while sweeping batch size for the same culling or animation workload.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.5.2–18.5.3 · pp. 809–812 · Fig. 18.11
