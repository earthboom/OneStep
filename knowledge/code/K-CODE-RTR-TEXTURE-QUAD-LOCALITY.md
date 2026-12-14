---
id: K-CODE-RTR-TEXTURE-QUAD-LOCALITY
title: "Why can mip selection and neighboring texture accesses improve cache reuse?"
summary: "Choose the mip from the actual shader coordinate footprint and preserve locality among nearby texture reads."
kind: reference
scope: "Quad gradients, Morton texture layout and compressed sampling"
keywords: ["coarse fine texture derivatives","Morton swizzled texture layout","texture mip cache locality","render target sampling decompression","텍스처 거친 미분 세밀 미분","모턴 스위즐 텍스처 배치","텍스처 밉 캐시 지역성","렌더 타깃 샘플링 압축 해제"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-QUADS, K-CODE-RTR-BLOCK-COMPRESSION]
---

# Why can mip selection and neighboring texture accesses improve cache reuse?

## Guidance

Estimate gradients from neighboring quad lanes when valid. Use a footprint-sized mip, and compare locality for coherent and scattered texture coordinates.

## Applicability and exceptions

Divergence and discontinuities can give invalid or misleading implicit gradients. Hardware may or may not sample a compressed render target directly.

## Checks

Vary the mip bias and UV locality independently. Inspect texture bytes, stalls and visual aliasing.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.8 · pp. 1017–1019 · Figs. 23.14–23.15 · Eq. 23.14
