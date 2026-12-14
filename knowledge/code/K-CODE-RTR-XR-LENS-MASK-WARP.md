---
id: K-CODE-RTR-XR-LENS-MASK-WARP
title: "Why are the hidden-area mask and lens-distortion mesh separate passes?"
summary: "Mask hidden pixels before scene shading. After rendering, map display pixels back to the scene texture and compensate per-channel distortion."
kind: reference
scope: "XR visibility masks, distortion and chromatic correction"
keywords: ["hidden area mesh","XR lens distortion mesh","barrel pincushion correction","chromatic aberration RGB UV","숨은 영역 메시","XR 렌즈 왜곡 메시","배럴 핀쿠션 보정","RGB UV 색수차"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-RENDER-LAYERS, K-CODE-RTR-QUADS]
---

# Why are the hidden-area mask and lens-distortion mesh separate passes?

## Guidance

Use a runtime-provided visibility mask to skip invisible target regions when supported. Understand how an inverse-warp mesh stores per-channel sampling coordinates on the display grid.

## Applicability and exceptions

Visible regions, optical mapping and channel corrections depend on the headset. The mask saves scene shading work and trimming the display mesh saves composition work.

## Checks

Inspect visible edges and channel alignment through the runtime. Compare scene and composition timing with matched target sizes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.2.2, pp. 921–922 · §21.3, pp. 924–927 · Figs. 21.3, 21.5–21.6
