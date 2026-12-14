---
id: K-CODE-RTR-COMPACT-FRAMEBUFFER
title: "How can chroma subsampling lower render target bandwidth?"
summary: "Store full-rate luma with alternating chroma, then reconstruct chroma from neighbors with similar luma."
kind: reference
scope: "Mosaic YCoCg render targets and edge-aware color reconstruction"
keywords: ["YCoCg framebuffer","checkerboard chroma subsampling","edge-directed chroma reconstruction","render target byte footprint","YCoCg 프레임버퍼","체커보드 색차 서브샘플링","경계 인식 색차 복원","렌더 타깃 원시 바이트"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PIPELINE-BOTTLENECK-TEST]
---

# How can chroma subsampling lower render target bandwidth?

## Guidance

Store Y and Co or Cg at each pixel. Average the contributing chroma neighbors with abs(delta Y) below the threshold. Supply a fallback if none qualify.

## Applicability and exceptions

Raw payload savings do not equal external bandwidth savings. Check alpha semantics, HDR range, and hue-only edges. The paper's Listing 2 resolves the reversed threshold ordering in the printed equation.

## Checks

With the CPU test's four neighbors, the ordinary average gives −0.07 and selecting by a luma threshold gives +0.12.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.4.6 · pp. 804–805 · Fig. 18.7 · Eq. 18.3

[Chapter 18 CPU example](../sources.md#src-rtr4-study-evidence).

[Mavridis and Papaioannou, §4 Listing 2](https://graphics.cs.aueb.gr/graphics/docs/papers/YcoCgFrameBuffer.pdf#page=8).
