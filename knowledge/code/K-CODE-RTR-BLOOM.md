---
id: K-CODE-RTR-BLOOM
title: "Why does bloom flicker on a small moving emitter?"
summary: "A coarse downsample can miss the emitter before the bloom kernel is applied."
kind: reference
scope: "Bloom from bright scene-linear values"
keywords: ["HDR bloom","bright-pass filter","bloom downsample","glare intensity","HDR 블룸","밝기 추출 필터","블룸 축소","발광점 깜박임"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TONE-MAPPING]
---

# Why does bloom flicker on a small moving emitter?

## Guidance

Inspect bright extraction and the first downsample using controlled HDR input. Filter the footprint before applying wide blur or multi-level accumulation.

## Applicability and exceptions

Clipping before processing collapses distinct bright intensities. Threshold and exposure units must agree.

## Checks

Move a single value of 16 through four positions of a 2-by-2 block. The box average remains 4 while a fixed point sample toggles between 16 and zero.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.3 · pp. 526–528 · Fig. 12.9

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
