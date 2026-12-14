---
id: K-CODE-RTR-PARALLEL-COMMAND-RECORDING
title: "How can multiple CPU threads record graphics work safely?"
summary: "Record commands in thread-owned allocators or pools and submit them with explicit lifetime and dependency handling."
kind: reference
scope: "Parallel host recording in conventional explicit graphics APIs"
keywords: ["parallel command buffer recording","per-thread command pool","command allocator fence","D3D11 deferred context recording","병렬 명령 버퍼 기록","스레드별 명령 풀","명령 할당기 펜스","D3D11 지연 컨텍스트 기록"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RENDER-JOB-GRAPH]
---

# How can multiple CPU threads record graphics work safely?

## Guidance

Assign recording resources to workers or synchronize their use. Submit command buffers in dependency order. Retire command storage and referenced dynamic data when GPU work completes.

## Applicability and exceptions

Many small lists add recording, execution and memory costs. APIs distinguish recording from submission and from queue overlap. Validate target API rules before reuse.

## Checks

Compare one recording worker and multiple workers using identical draws. Track command buffer counts, CPU time, GPU idle time and ownership through the completion fence.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.5.4 · pp. 812–814 · Fig. 18.12

[Khronos Vulkan threading guide](https://docs.vulkan.org/guide/latest/threading.html).

[Microsoft D3D12 command recording](https://learn.microsoft.com/en-us/windows/win32/direct3d12/recording-command-lists-and-bundles).
