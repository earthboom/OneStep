---
id: K-CODE-RTR-DENOISING-EDGE-ERROR
title: "How can a denoiser lower average error and worsen an edge?"
summary: "Averaging decreases noise variance but crossing a true signal edge can introduce systematic bias."
kind: reference
scope: "Spatial reconstruction, bias and edge-guided validation"
keywords: ["denoising edge bias","noise variance versus blur","edge guided reconstruction","denoiser boundary error","디노이징 경계 바이어스","잡음 분산과 경계 흐림","경계 유도 복원","디노이저 경계 오차"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-PATH-TRACING, K-CODE-RTR-TEMPORAL-AA]
---

# How can a denoiser lower average error and worsen an edge?

## Guidance

Inspect true discontinuities independently of flat regions. Compare raw, filtered and higher-sample reference images. Use valid guides such as depth, normals or identity to avoid mixing unrelated surfaces.

## Applicability and exceptions

Guides can disagree with radiance, especially in reflections or at disocclusions. A pointwise error metric and a still image are insufficient checks for temporal stability.

## Checks

In the study model compare the full signal and an eight-pixel edge band. For an engine, add camera motion and visible thin detail.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §24.1 · pp. 1043–1045 · Figs. 24.2–24.3 · [CPU filtering check](../sources.md#src-rtr4-study-evidence) · [Chaitanya et al.](https://research.nvidia.com/publication/2017-07_interactive-reconstruction-monte-carlo-image-sequences-using-recurrent)
