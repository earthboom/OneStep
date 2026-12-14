---
id: K-CODE-RTR-TERRAIN-TILE-LOD
title: "How can terrain keep its boundary closed while changing LOD?"
summary: "Use compatible boundary samples or stitch patterns, and keep a coarse parent while finer children load."
kind: reference
scope: "Geometry clipmaps, chunked terrain LOD and tile screen-space error"
keywords: ["geometry clipmap","chunked terrain LOD","terrain edge stitching","symmetric Hausdorff mesh error","지오메트리 클립맵","청크 지형 LOD","지형 타일 경계 접합","대칭 하우스도르프 메시 오차"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-LOD-PROJECTED-ERROR, K-CODE-RTR-WORLD-CELL-STREAMING, K-CODE-RTR-EDGE-STITCHING]
---

# How can terrain keep its boundary closed while changing LOD?

## Guidance

For chunked LOD, descend only when the error requires it and children are resident. Use skirts, stitching, morphing or matching tessellation as appropriate. A restricted quadtree limits neighbor-level patterns.

## Applicability and exceptions

Clipmaps use nested view-centered regular grids, unlike a world-fixed chunked hierarchy. Hausdorff uses the maximum nearest-point distance in each direction, then the larger one. Samples only approximate continuous meshes.

## Checks

Compare mismatched neighbor levels under camera motion and delayed IO. In the point-set example A={0,1,4} and B={0,1}, directed errors are 3 and 0, with symmetric error 3.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.10.4 · pp. 872–879 · Figs. 19.44–19.52 · Eq. 19.10

[Chapter 19 CPU example](../sources.md#src-rtr4-study-evidence).

[Losasso and Hoppe, Geometry Clipmaps](https://hhoppe.com/geomclipmap.pdf#page=1).

[Author corrigenda p. 875](https://www.realtimerendering.com/corrigenda.html).
