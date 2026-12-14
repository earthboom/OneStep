---
id: K-CODE-RTR-CURVED-TRIANGLE
title: "When do PN triangles and Phong tessellation change a silhouette?"
summary: "Both use vertex positions and normals to build curved geometry, with different patch degrees and shading normals."
kind: reference
scope: "Point-normal and Phong enhancement of coarse triangle meshes"
keywords: ["PN triangles","point-normal triangle","Phong tessellation","PN shared-edge controls","PN 삼각형","점 법선 삼각형","퐁 테셀레이션","PN 공통 변 제어점"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PARAMETRIC-PATCH, K-CODE-RTR-PATCHES]
---

# When do PN triangles and Phong tessellation change a silhouette?

## Guidance

PN triangles derive cubic control positions and a separate quadratic normal patch. Phong tessellation projects a barycentric point to vertex tangent planes, blends them, and uses a shape factor.

## Applicability and exceptions

Equal edge endpoints are insufficient when hard normals differ. Match the edge shape and sampled parameter values, or apply a crease-specific rule.

## Checks

Reversing a PN edge preserves its sampled shape when normals agree. Replacing one endpoint normal in the test produced a 0.15-unit gap at its midpoint.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.2.4–17.2.5 · pp. 744–749 · Figs. 17.27–17.32 · Eqs. 17.43–17.51

[Chapter 17 CPU example](../sources.md#src-rtr4-study-evidence).
