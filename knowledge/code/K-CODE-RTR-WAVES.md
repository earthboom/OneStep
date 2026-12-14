---
id: K-CODE-RTR-WAVES
title: "Why can a GPU stay busy during a texture fetch?"
summary: "Other ready waves can hide memory latency. Register pressure and divergent paths can reduce useful work."
kind: reference
scope: "Data-parallel shader execution with resident waves"
keywords: ["latency hiding","SIMD","wave","warp","wavefront","lane","occupancy","thread divergence","register pressure","지연 숨기기","웨이브","워프","웨이브프런트","레인","점유율","분기 발산","레지스터 압력"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-PIPELINE]
---

# Why can a GPU stay busy during a texture fetch?

## Guidance

SIMD applies an instruction across data lanes. A wave of shader threads is also called a warp or wavefront. While one waits for a texture result, the scheduler can issue ready instructions from another. This latency hiding sustains throughput.

## Applicability and exceptions

Occupancy describes resident work relative to capacity. Register pressure can limit residency. Thread divergence leaves lanes inactive while other paths run. A uniform decision can take a single path. Wave width varies with the target.

## Checks

Compare register use, resident waves, active lanes and time on matched inputs. Higher occupancy alone cannot predict the faster shader.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §3.1 · pp. 29–33 · Fig. 3.1 · [HLSL Shader Model 6.0](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/hlsl-shader-model-6-0-features-for-direct3d-12)

Source review only. The checks above are proposed exercises.
