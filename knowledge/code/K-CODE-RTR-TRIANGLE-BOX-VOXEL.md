---
id: K-CODE-RTR-TRIANGLE-BOX-VOXEL
title: "Which axes are needed for triangle-box overlap in voxelization?"
summary: "Use three box face axes, the triangle normal, and up to nine box-axis and triangle-edge cross products."
kind: reference
scope: "Triangle-AABB SAT for geometry and voxel cells"
keywords: ["triangle box overlap SAT","triangle AABB thirteen axes","conservative voxelization triangle","triangle edge box axis cross","삼각형 상자 분리축 검사","삼각형 AABB 13개 축","삼각형 보수적 복셀화","삼각형 모서리 상자 축 외적"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-CONVEX-SEPARATING-AXIS, K-CODE-RTR-PLANE-BOX-EXTENT]
---

# Which axes are needed for triangle-box overlap in voxelization?

## Guidance

Center the box at the local origin. Compare triangle projections to the symmetric box extent. The endpoints of an edge project equally onto its corresponding cross axis.

## Applicability and exceptions

A missed boundary cell can break conservative coverage. Degenerate axes and degenerate input triangles require deliberate handling.

## Checks

Check contact on cell faces, edges and corners, then compare the cell mask to another conservative intersection method.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.12 · pp. 974–975 · Fig. 22.21 · Eqs. 22.22–22.24
