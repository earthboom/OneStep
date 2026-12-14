---
id: K-CODE-RTR-VIRTUAL-TEXTURE-RESIDENCY
title: "How does a virtual texture handle a requested tile that is not resident?"
summary: "Translate virtual tile locations into a physical cache, request missing data and sample a resident coarser mip until it arrives."
kind: reference
scope: "Sparse virtual texturing and tile feedback"
keywords: ["virtual texture page table","virtual texture tile feedback","resident mip fallback","virtual texture pool thrashing","가상 텍스처 페이지 테이블","가상 텍스처 타일 피드백","상주 밉 대체","가상 텍스처 풀 스래싱"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-MIPMAP, K-CODE-RTR-DELAYED-READBACK]
---

# How does a virtual texture handle a requested tile that is not resident?

## Guidance

Use feedback to request visible tiles, prioritize them and publish the mapping only when physical data are ready. Keep suitable coarse coverage resident.

## Applicability and exceptions

Feedback is delayed and can miss secondary passes. Padding must support texture filtering. A saturated pool can repeatedly evict tiles still needed.

## Checks

Follow a rapid camera path and log requested and resident mip, fallback duration, eviction, IO and upload bytes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.10.1 · pp. 867–870 · Figs. 19.39–19.41

[Epic virtual texture memory pools](https://dev.epicgames.com/documentation/unreal-engine/virtual-texture-memory-pools-in-unreal-engine).
