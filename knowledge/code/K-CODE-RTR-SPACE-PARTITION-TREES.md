---
id: K-CODE-RTR-SPACE-PARTITION-TREES
title: "How do k-d trees and loose octrees handle crossing objects?"
summary: "Choose a partition and assignment policy that balances tighter queries against duplication and update cost."
kind: reference
scope: "Axis-aligned and polygon-aligned BSP, quadtrees and loose octrees"
keywords: ["axis-aligned BSP","loose octree","overlapping cell assignment","polygon-aligned BSP order","축 정렬 BSP","느슨한 옥트리","겹치는 셀의 물체 배정","다각형 정렬 BSP 순서"]
status: active
checked_at: "2026-12-12"
---

# How do k-d trees and loose octrees handle crossing objects?

## Guidance

A k-d tree splits with an axis-perpendicular plane. Choose whether crossing objects remain in the parent, reference both children or split. A loose octree expands cells while keeping their centers.

## Applicability and exceptions

Polygon-aligned BSP can give exact occlusion order if crossing polygons are split. Overlap in a loose tree weakens ordering and can increase queries.

## Checks

Move an object across a cell centerline and compare object references, reinsertion count and query work across structures.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.1.2–19.1.3 · pp. 822–827 · Figs. 19.3–19.6
