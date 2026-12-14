---
id: K-CODE-RTR-SHADOW-MAP
title: "Can an offscreen object shadow a visible floor?"
summary: "Keep casters between the light and visible receivers, then compare both depths in the same light projection."
kind: reference
scope: "Opaque shadow mapping for directional, spot and point lights"
keywords: ["shadow map","shadow caster","light space depth","offscreen caster","omnidirectional shadow","그림자 맵","섀도 맵","가림체","광원 공간 깊이","화면 밖 그림자","전방향 그림자"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-VISIBILITY]
---

# Can an offscreen object shadow a visible floor?

## Guidance

Store the nearest depth from the light. Project the visible receiver into that map. With increasing depth, a receiver farther than the stored value plus tolerance is blocked.

## Applicability and exceptions

Camera culling can discard a relevant caster. Check the light bounds, cube seams, alpha cutouts and depth convention before widening the filter.

## Checks

Keep a floor in view and pan past its caster. Inspect the light depth at the projected floor point and compare against the receiver depth.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.4 · pp. 234–236 · Figs. 7.10–7.11

Source review only. The checks above are proposed exercises.
