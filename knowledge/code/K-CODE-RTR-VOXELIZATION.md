---
id: K-CODE-RTR-VOXELIZATION
title: "Does a voxelized surface also mark its interior?"
summary: "Surface voxelization marks the boundary while solid voxelization classifies the volume."
kind: reference
scope: "Mesh-to-voxel conversion and occupancy classification"
keywords: ["surface voxelization","solid voxelization","conservative voxelization","6-separating voxelization","slicemap","표면 복셀화","솔리드 복셀화","보수적 복셀화","복셀 이웃 연결성","슬라이스맵"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VOXEL-STORAGE]
---

# Does a voxelized surface also mark its interior?

## Guidance

Choose whether cells represent intersected surfaces or occupied interiors. Use connectivity consistent with subsequent flood fill or traversal.

## Applicability and exceptions

Six-view depth or silhouette carving can fill hidden cavities. Partial dynamic views can leave stale occupancy.

## Checks

Voxelize a hollow shell, inspect a cross section, and compare face-only connectivity with diagonal neighbors.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.10.3 · pp. 580–582 · Fig. 13.30 · [Schwarz and Seidel, 2010](https://michael-schwarz.com/research/publ/2010/vox/)
