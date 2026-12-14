---
id: K-CODE-RTR-PATCHES
title: "How do adjacent tessellated patches meet without cracks?"
summary: "Match the sampling pattern and the evaluated positions along the shared edge of two patches."
kind: reference
scope: "Hardware tessellation of neighboring surface patches"
keywords: ["tessellation","patch","hull shader","tessellator","domain shader","tessellation factor","테셀레이션","패치","헐 셰이더","테셀레이터","도메인 셰이더","분할 계수"]
status: active
checked_at: "2026-12-11"
---

# How do adjacent tessellated patches meet without cracks?

## Guidance

A patch describes a surface with control points. The hull shader prepares control points and tessellation factors. The fixed-function tessellator generates domain locations and connectivity. The domain shader evaluates the surface and attributes at each location.

## Applicability and exceptions

Interior density may differ between patches. Matching outer tessellation factors helps align boundary samples, but inconsistent displacement can still separate final positions.

## Checks

Inspect the shared edge in wireframe, compare the outer factors and evaluate corresponding points with displacement disabled and enabled.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §3.6 · pp. 44–46 · Figs. 3.9–3.11

Source review only. The checks above are proposed exercises.
