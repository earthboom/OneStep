---
id: K-CODE-RTR-VISIBILITY-BUFFER
title: "What does a visibility buffer need to reconstruct a shaded surface?"
summary: "Fetch primitive and instance data with stored IDs and use barycentric interpolation to recover surface attributes."
kind: reference
scope: "Primitive-ID surfaces, interpolation and texture gradients"
keywords: ["visibility buffer primitive ID","visibility buffer barycentrics","visibility material reconstruction","visibility buffer texture gradients","가시성 버퍼 삼각형 ID","가시성 버퍼 무게중심 좌표","가시성 버퍼 재질 복원","가시성 버퍼 텍스처 기울기"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DEFERRED-TEXTURING, K-CODE-RTR-QUADS]
---

# What does a visibility buffer need to reconstruct a shaded surface?

## Guidance

Use recorded IDs to index the visible primitive and instance. Reconstruct barycentrics from a ray-triangle hit or store them in the visibility pass. Recover UVs, normals and other needed attributes with surface-consistent gradients.

## Applicability and exceptions

ID packing depends on scene range and sample conventions. Deformation, triangle boundaries and small triangles can raise reconstruction cost. Use perspective-correct weights when starting from projected barycentrics.

## Checks

Compare reconstructed UV, normals, depth and mip choice to geometry-pass outputs on instanced, deforming and foreshortened triangles.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.5 · pp. 906–908 · Fig. 20.12
