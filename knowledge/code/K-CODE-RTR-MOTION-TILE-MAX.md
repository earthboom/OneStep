---
id: K-CODE-RTR-MOTION-TILE-MAX
title: "Why inspect neighboring velocity tiles before gathering motion blur?"
summary: "A source inside another tile can move into the current pixel during exposure."
kind: reference
scope: "Tile-based screen-space motion blur"
keywords: ["TileMax","NeighborMax","motion blur depth test","motion blur reconstruction","타일 최대 속도","이웃 타일 최대 속도","모션 블러 깊이 검사","모션 블러 재구성"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VELOCITY-BUFFER]
---

# Why inspect neighboring velocity tiles before gathering motion blur?

## Guidance

Use a nearby maximum vector to bound the search, then check whether individual samples reach the pixel and whether depth permits their contribution.

## Applicability and exceptions

The maximum direction is only a search guide. Multiple crossings and hidden backgrounds still require approximations.

## Checks

Move an object across a tile edge, then place an opaque near bar in front of it. Compare the velocity tiles, depth and final coverage.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.5 · pp. 540–542 · Figs. 12.19–12.20
