---
id: K-CODE-RTR-DEFORMABLE-SCENE-REPRESENTATION
title: "When do fields help render an editable or deformable world?"
summary: "Select scene representation by the update and rendering queries it must support, then measure resolution and storage costs."
kind: reference
scope: "Voxel, point and distance-field scene representation tradeoffs"
keywords: ["deformable signed distance field scene","voxel dynamic update cost","editable world scene representation","point cloud rendering support","변형 가능한 부호 거리장 씬","복셀 동적 갱신 비용","편집 가능 세계 표현","점군 렌더링 표현"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-SDF-SPHERE-TRACING, K-CODE-RTR-HARDWARE-RT-WORK]
---

# When do fields help render an editable or deformable world?

## Guidance

Choose a mesh, voxel structure, point cloud or SDF according to the needed editing, sampling, intersection and shading operations. Track which representation the primary view, lighting and simulation each read.

## Applicability and exceptions

High resolution and dynamic updates can increase field storage and update cost. A field used for safe ray stepping needs a valid distance bound.

## Checks

Track update time, memory and intersection accuracy during a small edit and near thin detail, including the cost of converting between representations.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §24.1 · pp. 1045–1046 · Fig. 24.4 · [Aaltonen, Claybook](https://gdcvault.com/play/1025030/Advanced-Graphics-Techniques-Tutorial-GPU)
