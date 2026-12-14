---
id: K-CODE-RTR-LIGHT-FIELD
title: "What does a light field retain for novel views?"
summary: "It samples outgoing light across both viewing positions and directions."
kind: reference
scope: "View interpolation from sampled imagery"
keywords: ["light field rendering","light field sampling","Lumigraph","novel view interpolation","라이트 필드 렌더링","라이트 필드 표본","루미그래프","새 시점 보간"]
status: active
checked_at: "2026-12-12"
---

# What does a light field retain for novel views?

## Guidance

Build the requested view from nearby ray samples. Inspect foreground and background parallax independently.

## Applicability and exceptions

Sparse angular or spatial sampling affects occlusion and view-dependent detail. Motion outside the capture range needs additional information.

## Checks

Slide the viewpoint through captured positions past a foreground edge and check for doubled contours.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.4 · p. 549
