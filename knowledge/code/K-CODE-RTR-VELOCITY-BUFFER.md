---
id: K-CODE-RTR-VELOCITY-BUFFER
title: "Why is a moving character sharp with camera-only blur?"
summary: "Depth reprojection with camera matrices assumes a stationary world point."
kind: reference
scope: "Velocity from corresponding surface locations in two frames"
keywords: ["velocity buffer","screen-space velocity","previous model transform","camera-only motion vectors","속도 버퍼","화면 공간 속도","이전 모델 변환","카메라 모션 벡터"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-REPROJECTION-DEPTH]
---

# Why is a moving character sharp with camera-only blur?

## Guidance

For moving geometry, project the corresponding old and new positions with their respective camera and model states, then subtract in screen coordinates.

## Applicability and exceptions

Include previous deformation where applicable. Check sign, units, jitter, frame timing and invalid history after cuts.

## Checks

Freeze the camera and move just the object, then freeze the object and move just the camera. Inspect the velocity separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.5 · pp. 538–542 · Fig. 12.20
