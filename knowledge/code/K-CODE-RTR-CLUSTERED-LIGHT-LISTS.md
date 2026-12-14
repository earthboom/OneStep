---
id: K-CODE-RTR-CLUSTERED-LIGHT-LISTS
title: "Why do near and far surfaces in one tile read different clustered light lists?"
summary: "Index a three-dimensional view cell by screen tile and view depth. Store lights that can overlap that cell."
kind: reference
scope: "View-space grids for forward and deferred light assignment"
keywords: ["clustered shading light lists","view depth slices","exponential cluster slicing","clustered forward lighting","클러스터드 셰이딩 조명 목록","뷰 깊이 슬라이스","지수 깊이 클러스터 분할","클러스터드 포워드 조명"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TILED-LIGHT-LISTS, K-CODE-RTR-TILE-DEPTH-MASK]
---

# Why do near and far surfaces in one tile read different clustered light lists?

## Guidance

Build a fixed view grid from camera parameters and insert lights into all cells their conservative bounds touch. Use a receiver's position to fetch its cell list. The same grid can index local decal and probe volumes.

## Applicability and exceptions

Exponential slices can produce long lists at great distances. Pruning against visible opaque depth, AABBs or normal cones narrows which receivers can safely reuse the list.

## Checks

Compare candidate distributions while moving the camera past depth discontinuities and a row of lights. Check transparent and volumetric receivers against an unpruned reference.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.4 · pp. 898–905 · Fig. 20.10; Table 20.1
