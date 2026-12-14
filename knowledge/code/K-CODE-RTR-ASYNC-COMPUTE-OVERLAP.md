---
id: K-CODE-RTR-ASYNC-COMPUTE-OVERLAP
title: "When does overlapping compute with graphics shorten the GPU frame?"
summary: "Look for independent workloads with complementary resource demand and compare the whole GPU timeline."
kind: reference
scope: "Graphics/compute queue overlap and synchronization"
keywords: ["async compute overlap","GPU queue contention","graphics compute fence wait","cross-queue GPU timing","비동기 컴퓨트 겹침","GPU 큐 자원 경쟁","그래픽스 컴퓨트 펜스 대기","큐 간 GPU 타이밍"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RENDER-TIMELINE, K-CODE-RTR-COMPUTE]
---

# When does overlapping compute with graphics shorten the GPU frame?

## Guidance

Look for spare compute resources during a compatible graphics pass. Retain required barriers and fences. Use live queue timing to assess overlap and completion of the dependent pass.

## Applicability and exceptions

Concurrent work can compete for units, registers or bandwidth. Long compute can keep a graphics dependency waiting. Replay timing can serialize queues.

## Checks

Toggle the async path for the same render work. Record queue overlap, GPU frame time, contention counters and the first dependent graphics pass.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · Chapter 18 introduction and §18.5.3 · pp. 784, 811–812

[NVIDIA, Async Compute and Overlap](https://developer.nvidia.com/blog/advanced-api-performance-async-compute-and-overlap/).

[AMD, Asynchronous Queues](https://gpuopen.com/learn/concurrent-execution-asynchronous-queues/).
