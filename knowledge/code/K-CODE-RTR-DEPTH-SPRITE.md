---
id: K-CODE-RTR-DEPTH-SPRITE
title: "Why does a flat impostor intersect the backdrop incorrectly?"
summary: "The true surface can be ahead of the wall while the proxy plane is behind it."
kind: reference
scope: "Image representations with per-texel depth or multiple captured layers"
keywords: ["depth sprite","nailboard","layered depth image","RGB delta sprite","깊이 스프라이트","네일보드","계층 깊이 이미지","임포스터 깊이 보정"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-IMPOSTOR]
---

# Why does a flat impostor intersect the backdrop incorrectly?

## Guidance

Use per-texel depth deviation to test the apparent surface. Store additional layers if small view changes reveal hidden surfaces.

## Applicability and exceptions

One captured depth sample cannot recover the far side. Quantization and clipping against the proxy can affect quality.

## Checks

A plane at 6 is behind a wall at 5. Applying an offset of -2 puts the represented surface at 4 and in front.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.7 · pp. 564–567 · Figs. 13.16–13.18

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
