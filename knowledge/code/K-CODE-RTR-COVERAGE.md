---
id: K-CODE-RTR-COVERAGE
title: "Which samples does a triangle cover and how do they get texture coordinates?"
summary: "Rasterization tests coverage at the configured sample positions. Interpolation supplies attributes to pixel shading for the covered area."
kind: reference
scope: "Triangle rasterization with interpolated vertex attributes"
keywords: ["rasterization","triangle setup","triangle traversal","coverage","fragment","perspective-correct interpolation","texture coordinates","multisampling","conservative rasterization","래스터화","삼각형 순회","커버리지","프래그먼트","원근 보정 보간","텍스처 좌표","멀티샘플링"]
status: active
checked_at: "2026-12-11"
---

# Which samples does a triangle cover and how do they get texture coordinates?

## Guidance

Triangle setup prepares edge equations. Triangle traversal finds covered samples. A fragment represents a primitive's contribution at a pixel, pending further tests. Perspective-correct interpolation accounts for differences in depth when deriving values such as texture coordinates from the vertices.

## Applicability and exceptions

A triangle can touch a pixel corner and miss a single center sample. Multisampling uses multiple sample locations. Conservative rasterization can include partially overlapping pixels. The chapter's logo example applies the texture during pixel processing.

## Checks

For a missing edge, inspect sample positions and coverage. For a stretched logo with the correct silhouette, inspect vertex texture coordinates and their interpolation first.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§2.4–2.5.1, 2.6 · pp. 21–23, 25–26 · Figs. 2.8–2.9. [Author corrections](https://www.realtimerendering.com/corrigenda.html) · 21, 22, 25. The text and figures were checked against the corrections. The diagnostic steps are proposed exercises without runtime measurements.
