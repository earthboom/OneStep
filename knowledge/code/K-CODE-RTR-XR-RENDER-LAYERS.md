---
id: K-CODE-RTR-XR-RENDER-LAYERS
title: "Which XR frame time should the app use when locating views and submitting layers?"
summary: "Use the intended display time consistently for view location and frame submission, then let the runtime compose the eye layers."
kind: reference
scope: "XR runtime frame submission and composition layers"
keywords: ["OpenXR predictedDisplayTime","xrWaitFrame xrLocateViews","XR composition layer submission","headset view pose timing","OpenXR 예측 표시 시각","XR 뷰 포즈 조회","XR 컴포지션 레이어 제출","헤드셋 프레임 시간 일치"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-EYE-PROJECTION, K-CODE-RTR-XR-MOTION-TO-PHOTON]
---

# Which XR frame time should the app use when locating views and submitting layers?

## Guidance

Locate eye views for the frame's target display time in the appropriate reference space. Submit the projections and images with the frame. Separate HUD and scene layers where their sampling or placement requirements differ.

## Applicability and exceptions

Use the runtime's frame pacing and view validity rules. An overlay layer still needs a meaningful stereo placement in relation to the rest of the scene.

## Checks

Log the intended display timestamp for pose queries and submission. Inspect the projection and layer placement of a static scene and HUD during head motion.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.3 · pp. 924–925 · [Khronos OpenXR Guide](https://github.com/KhronosGroup/OpenXR-Guide/blob/main/chapters/frame_submission.md)
