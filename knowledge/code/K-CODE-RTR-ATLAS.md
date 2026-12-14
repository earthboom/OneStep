---
id: K-CODE-RTR-ATLAS
title: "Why does an adjacent atlas image leak in at a distance?"
summary: "Protect each tile during mip generation and sampling, or use separate array layers for compatible images."
kind: reference
scope: "Batching images with atlases, arrays or handle-based access"
keywords: ["texture atlas","texture array","texture bleeding","bindless texture","Ptex","텍스처 아틀라스","텍스처 배열","색 번짐","밉 경계","바인드리스"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MIPMAP]
---

# Why does an adjacent atlas image leak in at a distance?

## Guidance

An atlas shares a single coordinate domain. Build per-tile mips with appropriate padding at each usable level and handle local wrapping explicitly. Texture array layers isolate images.

## Applicability and exceptions

Array layers must have compatible dimensions, format, mip structure and sample settings. Bindless access requires resource lifetime and residency management. Ptex uses face adjacency for filtering.

## Checks

Put contrasting colors in adjacent tiles. Force successive levels and inspect tile edges during repetition and minification.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §6.2.5 · pp. 190–192 · Fig. 6.20

Source review only. The checks above are proposed exercises.
