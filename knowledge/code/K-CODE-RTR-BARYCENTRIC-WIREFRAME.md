---
id: K-CODE-RTR-BARYCENTRIC-WIREFRAME
title: "How can a shader draw a triangle edge at a chosen pixel width?"
summary: "Multiply each screen-linear barycentric coordinate by the screen altitude to its opposite edge."
kind: reference
scope: "Single-pass filled triangle wireframes"
keywords: ["barycentric wireframe","screen space triangle altitude","single-pass wireframe","triangle edge pixel distance","무게중심 좌표 와이어프레임","화면 공간 삼각형 높이","단일 패스 와이어프레임","삼각형 변 픽셀 거리"]
status: active
checked_at: "2026-12-12"
---

# How can a shader draw a triangle edge at a chosen pixel width?

## Guidance

Take the minimum of the three screen distances and compare it with a pixel-based line width. Antialias the transition near the chosen width.

## Applicability and exceptions

A fixed barycentric threshold changes apparent width with the shape and scale of a triangle. Two visible triangles each contribute one side to a shared interior edge.

## Checks

For vertices (0, 0), (80, 0) and (0, 40) in screen pixels, the sample (16, 8) is about 21.47, 16 and 8 px from the opposite edges.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.4.1 · pp. 673–674 · Fig. 15.24

[Chapter 15 CPU example](../sources.md#src-rtr4-study-evidence).

[Bærentzen et al., Shader-Based Wireframe Drawing](https://cgg-journal.com/2008-2/06/index.html).
