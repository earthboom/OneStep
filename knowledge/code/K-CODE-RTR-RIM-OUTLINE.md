---
id: K-CODE-RTR-RIM-OUTLINE
title: "Why does a grazing-angle outline change in thickness?"
summary: "A threshold on the view-normal dot product selects an angular band on the surface."
kind: reference
scope: "Per-pixel normal-based outlines on shaded objects"
keywords: ["grazing-angle outline","normal view dot outline","shading normal silhouette","rim threshold thickness","사선 각도 윤곽","시선 법선 내적 윤곽","셰이딩 법선 실루엣","림 임계값 선 두께"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TOON-RAMP]
---

# Why does a grazing-angle outline change in thickness?

## Guidance

Compare a unit normal and a unit vector toward the camera in the same space. Select the normal source according to how much bump detail should affect the outline.

## Applicability and exceptions

The projection of the selected band depends on projected size and curvature. Visible hard faces can all lie outside the threshold.

## Checks

An orthographic sphere of projected radius 100 px with N·V < 0.3 has a rim about 4.61 px wide. Halving its projected size halves that width.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.2.1 · pp. 656–657 · Fig. 15.6

[Chapter 15 CPU example](../sources.md#src-rtr4-study-evidence).
