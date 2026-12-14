---
id: K-CODE-RTR-TEMPORAL-AA
title: "Why does an old silhouette trail a moving object?"
summary: "Reproject previous samples to the same surface and reject history when a newly revealed region has no match."
kind: reference
scope: "Temporal sampling and image-based edge reconstruction"
keywords: ["TAA","temporal antialiasing","ghosting","reprojection","motion vectors","jitter","FXAA","SMAA","MLAA","시간적 안티앨리어싱","잔상","재투영","모션 벡터","지터","형태 기반 후처리"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RESAMPLING]
---

# Why does an old silhouette trail a moving object?

## Guidance

Change subpixel positions over frames and accumulate corresponding samples. Motion vectors connect current surfaces to previous positions. Stale history across a visibility change can leave a trail.

## Applicability and exceptions

Color-only edge filters such as FXAA estimate shape from neighbors. They may blur text and cannot reliably recover a wire missing from all samples. A static image cannot establish temporal stability.

## Checks

Compare a still view, a pan and an object exposing the background. Inspect motion vectors and rejected history, then compare against the current frame without accumulation.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.4.2 · pp. 142–148 · Figs. 5.27–5.30

Source review only. The checks above are proposed exercises.
