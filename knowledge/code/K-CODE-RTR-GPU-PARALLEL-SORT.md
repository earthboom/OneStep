---
id: K-CODE-RTR-GPU-PARALLEL-SORT
title: "What changes when a parallel rasterizer redistributes work at a different stage?"
summary: "Identify whether geometry, fragments or completed images move, then track replication, ordering and load balance."
kind: reference
scope: "Sort-first, sort-middle, sort-last and serial bottlenecks"
keywords: ["sort first middle last graphics","sort-last fragment versus image","GPU architecture load balancing","Amdahl graphics speedup","그래픽스 소트 퍼스트 미들 라스트","소트 라스트 프래그먼트 이미지","GPU 부하 분배","그래픽스 암달 법칙"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-PIPELINE, K-CODE-RTR-PIPELINE-BOTTLENECK-TEST]
---

# What changes when a parallel rasterizer redistributes work at a different stage?

## Guidance

Locate the distribution point in the pipeline and which units own regions. Include both transferred bytes and ordering work in a bottleneck analysis.

## Applicability and exceptions

FIFO buffers absorb short bursts. Persistent serial work and bandwidth still bound throughput. Real devices can combine distribution approaches.

## Checks

Check Amdahl speedup of about 6.90 with 10 percent serial work and a twentyfold parallel speedup. In a trace, identify the new longest stage.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.9 · pp. 1019–1023 · Figs. 23.16–23.19 · Eq. 23.15
