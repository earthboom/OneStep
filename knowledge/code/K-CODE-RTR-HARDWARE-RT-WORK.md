---
id: K-CODE-RTR-HARDWARE-RT-WORK
title: "What work remains after hardware accelerates ray intersection?"
summary: "Distinguish acceleration-structure work, traversal and intersection, programmable shading, and ray locality."
kind: reference
scope: "Ray-tracing hardware and coherence"
keywords: ["hardware ray traversal intersection","ray coherence divergence","BLAS TLAS build cost","compressed BVH traversal precision","하드웨어 광선 순회 교차","광선 일관성 발산","BLAS TLAS 구축 비용","압축 BVH 순회 정밀도"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BVH-TRAVERSAL, K-CODE-RTR-RAY-BOX-SLABS, K-CODE-RTR-RAY-TRIANGLE-HIT]
---

# What work remains after hardware accelerates ray intersection?

## Guidance

Measure acceleration structure build or update, traversal and programmable ray work independently. Preserve conservative bounds when applying reduced precision.

## Applicability and exceptions

Ray coherence and dependent material or visibility shading can dominate different scenes. The API's BLAS and TLAS representation does not expose internal hardware organization.

## Checks

Compare coherent primary rays and scattered reflection rays with matching count. Measure build or refit and shading separately in moving scenes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.11 · p. 1039 · [DXR specification](https://microsoft.github.io/DirectX-Specs/d3d/Raytracing.html)
