---
id: K-CODE-RTR-POSITION-QUANTIZATION
title: "Why do touching meshes separate after position quantization?"
summary: "Equal source coordinates can round to different points when separately encoded grids disagree."
kind: reference
scope: "Fixed-rate position packing for adjacent meshes and terrain tiles"
keywords: ["position quantization seam","shared quantization grid","vertex position packing","aligned quantization offsets","위치 양자화 이음새","공통 양자화 격자","정점 위치 패킹","양자화 원점 정렬"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-EDGE-STITCHING]
---

# Why do touching meshes separate after position quantization?

## Guidance

Decode an integer across a bounded range using offset and scale. Use a common grid for touching surfaces, or a common encoding for the shared edge.

## Applicability and exceptions

A small per-vertex error does not guarantee that edges match. Validate decoded positions after object transforms and other position-processing stages.

## Checks

In a 3-bit example, source 0.49 becomes 0.50 and 0.56 on two displaced grids. Both become 0.50 on the common grid.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.6 · pp. 713–714 · Fig. 16.23

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).
