---
id: K-CODE-RTR-FRAME-PIPELINE-LATENCY
title: "How can two designs complete frames equally often with different latency?"
summary: "Compare the interval between completed frames with the age of one frame from start to completion."
kind: reference
scope: "Software frame pipelines and within-frame CPU parallelism"
keywords: ["inter-frame pipelining","intra-frame parallelism","frame pipeline latency","APP CULL DRAW pipeline","프레임 간 파이프라이닝","프레임 내부 병렬 처리","프레임 파이프라인 지연","APP CULL DRAW 파이프라인"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FRAME-TIME-AGGREGATION]
---

# How can two designs complete frames equally often with different latency?

## Guidance

Overlap APP, CULL and DRAW from different frames to improve cadence. Parallelize independent tasks within one frame to shorten its processing path when feasible.

## Applicability and exceptions

Queues and synchronization add delay. Collect real input-to-display latency separately. Streaming partial cull results can reduce waiting and also weaken global state sorting.

## Checks

Three 10 ms sequential stages with inter-frame overlap finish every 10 ms with 30 ms latency. Three independent 10 ms jobs on separate cores complete a frame in ideal 10 ms.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.5.1–18.5.2 · pp. 806–810 · Figs. 18.8–18.10

[Chapter 18 CPU example](../sources.md#src-rtr4-study-evidence).
