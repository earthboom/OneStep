---
id: K-CODE-RTR-COMPUTE
title: "When does a compute shader benefit from group cooperation?"
summary: "Use a dispatch for GPU-resident work that can reuse data within a thread group. Check synchronization and the cost of sharing."
kind: reference
scope: "GPU computing with a tiled image filter and HLSL group synchronization"
keywords: ["compute shader","GPU computing","thread group","shared memory","GroupMemoryBarrierWithGroupSync","dispatch","컴퓨트 셰이더","GPU 컴퓨팅","스레드 그룹","공유 메모리","그룹 동기화","디스패치"]
status: active
checked_at: "2026-12-11"
---

# When does a compute shader benefit from group cooperation?

## Guidance

A compute shader runs over a dispatch grid. In a blur, a thread group can stage nearby pixels in shared memory for several output locations. Keeping intermediate values on the GPU can avoid a CPU round trip.

## Applicability and exceptions

A group can contain multiple waves. GroupMemoryBarrierWithGroupSync waits for group-shared accesses and the arrival of all group threads. All must reach it through compatible control flow. Its scope is the group.

## Checks

For edge tiles, ensure out-of-range threads still reach required barriers. Compare the resulting image and GPU time with independent reads on the same input.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §3.10 · pp. 54–55 · Fig. 3.16 · [GroupMemoryBarrierWithGroupSync](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/groupmemorybarrierwithgroupsync) · [HLSL Shader Model 6.0](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/hlsl-shader-model-6-0-features-for-direct3d-12)

Source review only. The checks above are proposed exercises.
