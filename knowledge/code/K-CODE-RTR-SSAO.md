---
id: K-CODE-RTR-SSAO
title: "Why does screen-space occlusion darken a flat plane?"
summary: "A sphere of depth tests can include points below the surface. Reconstruct the receiver orientation and inspect the sampling domain."
kind: reference
scope: "Single-layer depth based AO"
keywords: ["SSAO","HBAO","GTAO","horizon angle","bilateral filter","화면 공간 차폐","지평선 각도","AO 잔상","평면 어두워짐","양방향 필터"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-AMBIENT-OCCLUSION]
---

# Why does screen-space occlusion darken a flat plane?

## Guidance

Compare the original spherical estimate with horizon methods. GTAO includes the normal-dependent cosine under a depth-heightfield assumption.

## Applicability and exceptions

A depth image omits hidden layers. Depth-aware filtering preserves boundaries but cannot restore missing surfaces.

## Checks

Test an isolated flat plane, add a corner, then pan across the edge with temporal history disabled and enabled.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.3.6 · pp. 457–463 · Figs. 11.14–11.17 · Eqs. 11.15–11.18

Source review only. The checks above are proposed exercises.
