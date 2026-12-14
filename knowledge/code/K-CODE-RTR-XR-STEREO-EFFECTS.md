---
id: K-CODE-RTR-XR-STEREO-EFFECTS
title: "Why can a screen-space HUD or effect look wrong in stereo?"
summary: "Keep disparity, occlusion and view-dependent effects consistent with the same scene geometry."
kind: reference
scope: "Stereo HUD, screen-space effects and geometric depth cues"
keywords: ["stereo HUD disparity","XR world-space reticle depth","stereo screen-space reflections","VR normal map parallax","스테레오 HUD 시차","XR 월드 공간 레티클 깊이","양안 화면 공간 반사","VR 노멀 맵 시차"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-EYE-PROJECTION, K-CODE-RTR-DEFERRED-SAMPLES]
---

# Why can a screen-space HUD or effect look wrong in stereo?

## Guidance

Place retained UI and cursors at meaningful 3D depths. Use compatible exposure across both eyes. Inspect each eye's coverage, depth and screen-space input when reflections or AO disagree.

## Applicability and exceptions

Normal maps can indicate small relief through shading, while nearby large geometry also needs convincing silhouette and stereo parallax. Specular highlights can legitimately shift with eye position.

## Checks

Test a close wall in front of the reticle, a reflective object at the screen edge, and relief at different distances. Inspect raw eye views and final composites.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.4 · pp. 932–935 · Figs. 21.10–21.11
