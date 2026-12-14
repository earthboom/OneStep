---
id: K-CODE-RTR-FRUSTUM-CLIP-PLANES
title: "How does a clip-space depth convention change frustum plane extraction?"
summary: "Derive world planes from homogeneous clip inequalities and use the actual z range and matrix multiplication convention."
kind: reference
scope: "World-space frustum planes from view-projection matrices"
keywords: ["frustum plane extraction","homogeneous clip inequalities","zero to one clip near plane","reverse Z frustum planes","절두체 평면 추출","동차 클립 부등식","0에서 1 클립 근평면","리버스 Z 절두체 평면"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-FRUSTUM-PLANE-MASK, K-CODE-RTR-PLANE-BOX-EXTENT]
---

# How does a clip-space depth convention change frustum plane extraction?

## Guidance

For column vectors and the inside-positive convention, the lower z plane comes from row 3 plus row 2 for minus-w depth and row 2 for zero-based depth. Normalize all four coefficients when distance is needed.

## Applicability and exceptions

Row-vector conventions transpose the extraction. Reverse Z can interchange physical near and far relative to the two numerical limits.

## Checks

Project points near each plane and compare direct homogeneous tests with extracted plane signs, including reversed depth.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.14.1 · pp. 983–984 · Eqs. 22.26–22.27
