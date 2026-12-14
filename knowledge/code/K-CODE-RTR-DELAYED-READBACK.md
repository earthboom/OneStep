---
id: K-CODE-RTR-DELAYED-READBACK
title: "How can a renderer read GPU results without waiting in the hot path?"
summary: "Schedule a copy and consume the readback slot only after its fence signals."
kind: reference
scope: "GPU-to-CPU readback of query, image or diagnostic results"
keywords: ["asynchronous GPU readback","readback heap fence","delayed query consumption","framebuffer readback stall","비동기 GPU 읽기 되돌림","읽기 버퍼 펜스","지연 쿼리 소비","프레임버퍼 읽기 스톨"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RENDER-TIMELINE]
---

# How can a renderer read GPU results without waiting in the hot path?

## Guidance

Copy into a readback ring and associate each slot with a frame ID and fence value. Read and reuse it after completion, according to the feature's latency requirement.

## Applicability and exceptions

Immediate consumers can force synchronization. Persistent mapping can have separate cache and visibility requirements; D3D12 Map itself does not imply GPU completion.

## Checks

Compare immediate waits and delayed result consumption with the same query count. Confirm values map to the right frame and never overwrite an in-flight slot.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.4.2 and §18.4.7 · pp. 794, 805

[Microsoft, D3D12 readback buffers](https://learn.microsoft.com/en-us/windows/win32/direct3d12/readback-data-using-heaps).
