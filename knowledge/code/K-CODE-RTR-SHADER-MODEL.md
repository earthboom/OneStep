---
id: K-CODE-RTR-SHADER-MODEL
title: "How does a draw call map shader inputs to GPU work?"
summary: "A draw can invoke one shader many times. Trace common and varying inputs separately from fixed-function operations and state."
kind: reference
scope: "Logical raster pipeline and shader terminology in the fourth edition"
keywords: ["unified shader architecture","fixed-function","draw call","uniform","varying","HLSL","GLSL","Shader Model","DXIL","SPIR-V","ISA","통합 셰이더","고정 기능","드로우 콜","공통 입력","셰이더 모델"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-PIPELINE]
---

# How does a draw call map shader inputs to GPU work?

## Guidance

A draw call submits primitives. A uniform such as a light color is shared across the draw. Varying data such as UV can differ across invocations. Fixed-function stages follow predefined rules. A unified shader architecture lets different programmable stages use the same pool of processors.

## Applicability and exceptions

HLSL and GLSL are source languages. Shader Model describes shader capabilities. DXIL and SPIR-V are examples of intermediate representations. The device instruction set is its ISA. The API stage diagram describes responsibilities. Physical scheduling and resource limits depend on the target.

## Checks

For a stretched logo, trace the bound texture, varying UV and sampler separately. Check the actual feature target before relying on the historical limits in Fig. 3.3.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§3.2–3.4 · pp. 34–41 · Figs. 3.2–3.6

Source review only. The checks above are proposed exercises.
