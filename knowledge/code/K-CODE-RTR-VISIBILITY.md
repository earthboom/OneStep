---
id: K-CODE-RTR-VISIBILITY
title: "Which color survives when opaque and transparent surfaces overlap?"
summary: "Check the depth test and depth writes for opaque surfaces. For transparency also inspect blending and draw order."
kind: reference
scope: "Conventional depth buffering with distinct depths and optional alpha blending"
keywords: ["pixel shading","merging","color buffer","depth test","depth writes","depth buffer","z-buffer","stencil buffer","alpha blending","픽셀 셰이딩","병합","색 버퍼","깊이 검사","깊이 쓰기","깊이 버퍼","스텐실 버퍼","알파 블렌딩"]
status: active
checked_at: "2026-12-11"
---

# Which color survives when opaque and transparent surfaces overlap?

## Guidance

Pixel shading computes candidate colors. Merging uses configured operations to update the color buffer. The depth test compares a candidate depth with the depth buffer (z-buffer). Depth writes record passing depths when enabled. A stencil buffer can restrict writes to selected regions. Blending combines incoming and stored colors.

## Applicability and exceptions

With distinct depths, opaque replacement, correct depth initialization, a closer-wins comparison and depth writes, the nearest surface wins regardless of order. The chapter uses smaller depths for nearer surfaces. Conventional alpha blending also needs color from behind the surface, so order matters.

## Checks

Test two overlapping surfaces in both draw orders and inspect the depth and color at one shared location after each draw. If transparent layers contribute, check their order and blend factors.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§2.5–2.6 · pp. 22–26 · Fig. 2.8. [Author corrections](https://www.realtimerendering.com/corrigenda.html) · 22. The text and figures were checked against the corrections. The diagnostic steps are proposed exercises without runtime measurements.
