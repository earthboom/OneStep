---
id: K-CODE-RTR-CACHE
title: "When is cached geometry suitable for animation playback?"
summary: "Use sampled vertex data for predetermined deformations and budget the stream against acceptable position error."
kind: reference
scope: "Precomputed mesh animation with predictable vertex samples"
keywords: ["geometry cache","quantization","spatial prediction","temporal prediction","residual encoding","지오메트리 캐시","양자화","공간 예측","시간 예측","잔차 압축"]
status: active
checked_at: "2026-12-11"
---

# When is cached geometry suitable for animation playback?

## Guidance

Quantize coordinates to reduce precision and size. Predict a vertex from adjacent geometry or prior motion and encode the residual. Small residuals tend to compress well.

## Applicability and exceptions

Quantization is lossy. Unpredictable motion weakens temporal prediction. A fixed sequence limits interactive control. Compression ratios from one sequence cannot predict another.

## Checks

Measure bytes per second and reconstruction error on the target sequence. Inspect fast motion, fine silhouettes and playback after jumps in time.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.6 · p. 92 · Geometry Cache Playback

Source review only. The checks above are proposed exercises.
