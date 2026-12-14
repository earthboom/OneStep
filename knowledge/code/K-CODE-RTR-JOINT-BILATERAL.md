---
id: K-CODE-RTR-JOINT-BILATERAL
title: "Why does an AO blur cross a corner with similar depth?"
summary: "Depth alone can miss a boundary between two surfaces with different normals."
kind: reference
scope: "Spatial denoising and guided upsampling of screen buffers"
keywords: ["joint bilateral filter","cross bilateral filter","edge-aware upsampling","nearest-depth upsampling","filter renormalization","결합 양방향 필터","교차 양방향 필터","경계 보존 업샘플링","가까운 깊이 업샘플링","가중치 재정규화"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-SEPARABLE-FILTER]
---

# Why does an AO blur cross a corner with similar depth?

## Guidance

Weight neighbors by spatial distance and a guide such as depth and normals. Divide by the sum of accepted weights.

## Applicability and exceptions

Data-dependent weights make ordinary separable and bilinear tap shortcuts approximate. Handle empty support.

## Checks

Reject the marked taps in Fig. 12.4. The surviving weights sum to about 0.87554. A constant input still returns that constant after division.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.1.1 · pp. 518–521 · Fig. 12.4

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
