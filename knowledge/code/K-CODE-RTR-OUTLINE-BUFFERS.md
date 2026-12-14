---
id: K-CODE-RTR-OUTLINE-BUFFERS
title: "Which screen buffers reveal silhouettes and creases?"
summary: "Detect ID changes for object separation and depth or normal changes for geometric edges."
kind: reference
scope: "Screen-space outlines and outline masks"
keywords: ["screen-space outline","object ID edge detection","depth normal outlines","outline mask dilation","화면 공간 윤곽선","물체 ID 경계 검출","깊이 법선 윤곽","윤곽 마스크 팽창"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-MSAA, K-CODE-RTR-JOINT-BILATERAL]
---

# Which screen buffers reveal silhouettes and creases?

## Guidance

Use point samples or integer loads for categorical IDs. Choose depth and normal thresholds in the space and units used by the buffer. Dilate a binary edge mask when a wider stroke is needed.

## Applicability and exceptions

An object-ID edge mask has no internal crease when both faces share one ID. Filtering, MSAA coverage and depth gradients can change the shape of the resulting mask.

## Checks

In the same sphere-and-box scene, turn the normal test off. The ID mask retains the outer box edge and the same-ID internal crease disappears.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.2.3 · pp. 660–665 · Figs. 15.13–15.17

[Chapter 15 CPU example](../sources.md#src-rtr4-study-evidence).
