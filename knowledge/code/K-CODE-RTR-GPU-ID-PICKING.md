---
id: K-CODE-RTR-GPU-ID-PICKING
title: "Which object did the user pick in the rendered image?"
summary: "Use a GPU ID buffer with matching visibility for the object actually drawn at a pixel."
kind: reference
scope: "Rasterized object picking and readback"
keywords: ["GPU ID picking","object ID buffer","off-axis picking pass","picking alpha cutout","GPU ID 피킹","오브젝트 ID 버퍼","오프축 선택 패스","알파 컷아웃 피킹"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-DELAYED-READBACK, K-CODE-RTR-VISIBILITY-BUFFER]
---

# Which object did the user pick in the rendered image?

## Guidance

Match camera, depth, alpha and GPU displacement. Keep exact IDs in the pick target and consume results with the request's frame and coordinates.

## Applicability and exceptions

An ordinary visible ID covers one selected layer. Use BVH selection for hidden candidates or repeated depth peeling if GPU visibility per layer is required.

## Checks

Pick overlapping objects, foliage holes and a moving camera. Check sample policy, ID retention and readback wait.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.1 · pp. 942–943
