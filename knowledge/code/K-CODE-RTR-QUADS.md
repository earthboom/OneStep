---
id: K-CODE-RTR-QUADS
title: "Why can a pixel shader run outside the covered part of a triangle?"
summary: "A 2×2 quad can use helper lanes to compute derivatives near a primitive edge. Only eligible outputs update the target."
kind: reference
scope: "Rasterized pixel shading and screen-space gradients"
keywords: ["pixel shader","fragment shader","quad","helper lane","derivatives","gradient","discard","multiple render targets","MRT","deferred shading","픽셀 셰이더","프래그먼트 셰이더","쿼드","보조 레인","화면 미분","다중 렌더 타깃","디퍼드 셰이딩"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-COVERAGE]
---

# Why can a pixel shader run outside the covered part of a triangle?

## Guidance

A pixel shader (fragment shader) consumes interpolated attributes. Differences between neighboring lanes in a quad estimate a gradient in screen space for tasks such as texture filtering. A helper lane supplies a value without storing a visible result. A discard instruction can also suppress fragment output.

## Applicability and exceptions

Nonuniform control flow can invalidate derivatives. Multiple render targets (MRT) let eligible fragments write several outputs, such as material attributes that deferred shading uses in a later pass.

## Checks

Trace which quad lanes supply UV differences and which samples are covered. Inspect derivatives around divergent branches and inspect each target before the lighting pass.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §3.8 · pp. 49–52 · Figs. 3.14–3.15 · [HLSL Shader Model 6.0](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/hlsl-shader-model-6-0-features-for-direct3d-12)

Source review only. The checks above are proposed exercises.
