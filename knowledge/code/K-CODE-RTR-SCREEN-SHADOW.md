---
id: K-CODE-RTR-SCREEN-SHADOW
title: "Why can a fine contact shadow disappear as the camera turns?"
summary: "Screen-space marching can recover small blockers only where camera depth contains them."
kind: reference
scope: "Fine contact details supplemented by camera depth"
keywords: ["screen-space shadows","contact shadows","depth ray marching","occlusion height","화면 공간 그림자","접촉 그림자","깊이 버퍼 레이 마칭","가림 높이"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-PARALLAX]
---

# Why can a fine contact shadow disappear as the camera turns?

## Guidance

March toward the light and compare projected samples with the camera depth field. Combine with a shadow method that covers offscreen geometry.

## Applicability and exceptions

Hidden and offscreen surfaces are absent. Terrain occlusion heights use a different field, obtained by searching vertically for sunlight.

## Checks

Keep the light and geometry fixed. Rotate until the blocker leaves the frame while its receiver remains visible. Compare with the screen-space term disabled.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.10 · pp. 262–264 · Fig. 7.32

Source review only. The checks above are proposed exercises.
