---
id: K-CODE-RTR-TILE-DEPTH-MASK
title: "Why does a 2.5D depth mask remove lights from a tile's empty gap?"
summary: "Divide the tile depth range into occupied bins and reject a light whose depth mask has no bit in common."
kind: reference
scope: "Depth-discontinuity culling with per-tile bitmasks"
keywords: ["2.5D light culling","tile depth occupancy mask","HalfZ light culling","depth discontinuity light list","2.5D 조명 컬링","타일 깊이 점유 비트마스크","HalfZ 조명 컬링","깊이 불연속 조명 목록"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TILED-LIGHT-LISTS]
---

# Why does a 2.5D depth mask remove lights from a tile's empty gap?

## Guidance

Mark a bin for each occupied depth and all bins conservatively touched by a candidate light. A zero bitwise AND rejects that light for the entire tile.

## Applicability and exceptions

A shared bin can contain separated surfaces and lights. The mask builds one list for the entire tile. A view-space cluster lookup uses a list for the receiver's slice.

## Checks

Test a near surface, a far one and a light between them. Compare exact and conservatively binned tests at equal depths and bin boundaries.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.3 · pp. 896–898 · Figs. 20.8–20.9
