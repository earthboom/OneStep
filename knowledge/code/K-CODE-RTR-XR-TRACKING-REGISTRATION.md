---
id: K-CODE-RTR-XR-TRACKING-REGISTRATION
title: "Why can an anchored AR object still slide relative to the room?"
summary: "Track the required degrees of freedom and align camera capture, anchor and render poses in a common space and time."
kind: reference
scope: "XR tracking, spatial anchors and AR registration"
keywords: ["AR registration pixel stick","spatial anchor tracking drift","XR 3-DOF 6-DOF pose","camera pose alignment","AR 등록 오차 픽셀 고정","공간 앵커 추적 드리프트","XR 3자유도 6자유도 포즈","카메라 포즈 정합"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-CLIPPING]
---

# Why can an anchored AR object still slide relative to the room?

## Guidance

Use orientation for rotation-only views and tracked translation for stable parallax. Express the scene pose, camera and anchor in consistent reference spaces and align them to the intended frame time.

## Applicability and exceptions

A spatial anchor supplies a reference pose. Real-world occlusion and illumination require additional inputs. Sensor-only position estimates can drift and anchor estimates can update.

## Checks

Check a rigid marker during head rotation, lateral movement and a tracking recovery. Compare the pose timestamp and reference space for each image.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.1–21.2.1 · pp. 916–921 · Fig. 21.2
