---
id: K-CODE-RTR-POINT-SPLATS
title: "Why does a point cloud look perforated or overfilled?"
summary: "A splat must cover gaps in projected point spacing without crossing real boundaries."
kind: reference
scope: "Point rendering with projected footprints and hierarchical sampling"
keywords: ["point cloud LOD","point splatting","surfel","eye-dome lighting","layered point cloud","포인트 클라우드 LOD","점 스플랫","서펠","아이돔 라이팅","계층 포인트 클라우드"]
status: active
checked_at: "2026-12-12"
---

# Why does a point cloud look perforated or overfilled?

## Guidance

Budget visible points by projected importance and size each splat to the local spacing. Use normals or a separate depth-based pass to show shape.

## Applicability and exceptions

Fixed radii leave gaps in sparse regions or join neighboring surfaces. Depth enhancement cannot supply missing scan points.

## Checks

For a square lattice spaced four pixels apart, a circular footprint must reach the center about 2.83 pixels away.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.9 · pp. 572–578 · Figs. 13.22–13.26

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
