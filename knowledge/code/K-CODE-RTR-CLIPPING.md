---
id: K-CODE-RTR-CLIPPING
title: "Locate a primitive relative to the camera and clip it at the view boundary"
summary: "Use homogeneous clip coordinates to clip a primitive before perspective division. A triangle crossing the boundary can survive with new vertices."
kind: reference
scope: "Conventional vertex processing and projection in a raster pipeline"
keywords: ["model space","world space","view space","perspective projection","orthographic projection","view frustum","clip coordinates","clipping","perspective division","NDC","screen mapping","모델 공간","월드 공간","뷰 공간","원근 투영","직교 투영","시야 절두체","클리핑","원근 나눗셈","화면 매핑"]
status: active
checked_at: "2026-12-11"
---

# Locate a primitive relative to the camera and clip it at the view boundary

## Guidance

A model transform places vertices from model space into world space. A view transform expresses the scene in view space relative to the camera. Perspective projection makes distant objects appear smaller. Orthographic projection preserves size with depth. With perspective projection the camera sees a truncated pyramid called the view frustum.

## Applicability and exceptions

Clipping keeps the portion inside the view volume and creates vertices at boundary intersections. Perspective division by w gives normalized device coordinates (NDC). Screen mapping places the result in the viewport. Depth range and axis conventions vary.

## Checks

Compare a triangle fully outside, one crossing a boundary and one fully inside. Check the transformed edges as well as the vertices. An intersecting triangle can have all three vertices outside.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §2.3 · pp. 14–21 · Figs. 2.3–2.7. [Author corrections](https://www.realtimerendering.com/corrigenda.html) · 16–26. The text and figures were checked against the corrections. The diagnostic steps are proposed exercises without runtime measurements.
