---
id: K-CODE-RTR-PROJECTED-DECAL
title: "How does a projected decal change the material before lighting?"
summary: "Reconstruct the receiver position, project it into a decal box, and blend the selected material channels before lighting."
kind: reference
scope: "Screen-space projected decals and receiver filtering"
keywords: ["projected decal box","G-buffer decal blending","clustered forward decal","decal receiver mask","투영 데칼 상자","지버퍼 데칼 블렌딩","클러스터드 포워드 데칼","데칼 수신 마스크"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DEFERRED-GBUFFER, K-CODE-RTR-TANGENT-SPACE]
---

# How does a projected decal change the material before lighting?

## Guidance

Rasterize a tight box to find candidates. Reconstruct the surface from depth, transform it into decal space, reject locations outside the box, and derive UVs. Filter receivers by ID, stencil or angle as needed.

## Applicability and exceptions

G-buffer blend hardware limits some normal combinations. Clustered forward shading can blend decals in the material shader, including eligible transparent surfaces. A deforming receiver may need a decal mapped before deformation.

## Checks

Inspect color, roughness and normal after decal application. Test overlap order, near-edge projection, masked receivers and motion.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.2 · pp. 888–892 · Figs. 20.4–20.5 · §20.4, p. 901
