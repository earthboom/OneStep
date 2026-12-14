---
id: K-CODE-RTR-RSM
title: "Why can a moving light produce both flicker and indirect leaks?"
summary: "An RSM samples lit surfaces as secondary sources. Sparse changing samples and missing second-segment visibility have different effects."
kind: reference
scope: "One-bounce indirect illumination from a light-space capture"
keywords: ["RSM","reflective shadow map","VPL","instant radiosity","반사형 그림자 맵","가상 점광원","손전등 간접광","간접광 깜박임"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADOW-MAP]
---

# Why can a moving light produce both flicker and indirect leaks?

## Guidance

Use depth, normal and reflected flux to form virtual point lights. Track sample changes separately from visibility between a VPL and the receiver.

## Applicability and exceptions

Temporal accumulation can suppress flicker while retaining a leak through a permanent blocker.

## Checks

Freeze the light and sample set. Place a barrier only on the path from the virtual source to the receiver.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.5.5 · pp. 491–493 · Fig. 11.32

Source review only. The checks above are proposed exercises.
