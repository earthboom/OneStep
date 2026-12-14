---
id: K-CODE-RTR-RENDER-TARGET-FAST-CLEAR
title: "How can a render target clear avoid writing every pixel?"
summary: "Represent qualifying tiles as cleared in metadata and materialize the value when the hardware needs it."
kind: reference
scope: "Lossless render-target compression and metadata clears"
keywords: ["GPU fast clear tile metadata","lossless render target compression","pre-cache post-cache compression","depth delta compression","GPU 패스트 클리어 타일 메타데이터","렌더 타깃 무손실 압축","캐시 전후 압축","깊이 델타 압축"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BLOCK-COMPRESSION, K-CODE-RTR-COMPACT-FRAMEBUFFER]
---

# How can a render target clear avoid writing every pixel?

## Guidance

Recognize cleared, compressed and raw tile states. Use supported clears and attachment operations. Track cache and external transfers rather than assuming fixed compression.

## Applicability and exceptions

Compressibility depends on content, format, usage and GPU. Memory reserved for worst-case tiles can differ from bytes transported.

## Checks

Compare uniform clears, coherent gradients and noisy content. Inspect compressed-write counters and texture reuse of the same target.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.5 · pp. 1007–1009 · Fig. 23.10 · §23.7, p. 1016
