---
id: K-CODE-RTR-DEFERRED-TEXTURING
title: "What can an opaque geometry pass save before sampling material textures?"
summary: "Keep enough material lookup data to sample textures after visibility, and keep alpha coverage available in the visibility pass."
kind: reference
scope: "Deferred texture fetch, material lookup and sampling footprints"
keywords: ["deferred texturing material lookup","virtual deferred texturing atlas","deferred+ gradients","deferred alpha cutout visibility","디퍼드 텍스처링 재질 조회","가상 디퍼드 텍스처 아틀라스","디퍼드 플러스 기울기","지연 알파 컷아웃 가시성"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DEFERRED-GBUFFER, K-CODE-RTR-DECAL-UV-DERIVATIVES]
---

# What can an opaque geometry pass save before sampling material textures?

## Guidance

Save UVs, tangent basis, material selection and a way to obtain texture gradients, or save IDs and reconstruct the inputs. Sample the material after opaque visibility is known.

## Applicability and exceptions

Alpha cutout lookup can be needed before visibility is known. Deferred texture samples can shift work to attribute retrieval, gradient computation, sample separation and material shader dispatch.

## Checks

Compare dense overdraw and low overdraw, cutouts and opaque solids. Inspect chosen mip at triangle boundaries and quantify geometry and material pass costs.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.5 · pp. 905–908 · Fig. 20.12
