---
id: K-CODE-RTR-MSAA
title: "Why does MSAA smooth a silhouette but miss a tiny reflection?"
summary: "Separate sample coverage and depth from shading frequency. Ordinary MSAA can share one shade across covered samples of a primitive."
kind: reference
scope: "Multisample rasterization with pixel-frequency shading"
keywords: ["SSAA","MSAA","sample frequency","centroid interpolation","resolve","RGSS","EQAA","슈퍼샘플링","MSAA 리졸브","표본 위치","샘플별 셰이딩","센트로이드 보간"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-COVERAGE]
---

# Why does MSAA smooth a silhouette but miss a tiny reflection?

## Guidance

SSAA evaluates full samples. MSAA samples visibility more frequently than shading by default. Resolve combines stored samples. Rotated positions can represent more near-horizontal edge levels than a regular grid.

## Applicability and exceptions

Per-sample shading changes the cost and result. Centroid interpolation helps avoid sampling outside the triangle but can affect derivatives. Wider resolve filters may soften details.

## Checks

Compare a silhouette and a highlight inside one triangle. Count covered samples independently of shader invocations. Two of four equally weighted samples estimate half coverage.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.4.2 · pp. 137–146 · Figs. 5.24–5.29 · Eq. 5.23

Source review only. The checks above are proposed exercises.
