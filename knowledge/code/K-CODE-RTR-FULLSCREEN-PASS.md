---
id: K-CODE-RTR-FULLSCREEN-PASS
title: "Why use a large triangle for post-processing?"
summary: "A triangle that encloses the viewport covers each output pixel while preserving screen-to-input texture coordinates."
kind: reference
scope: "Raster image processing from offscreen buffers"
keywords: ["fullscreen triangle","fullscreen pass","post-processing","ping-pong buffers","transient render target","전체 화면 삼각형","전체 화면 패스","후처리","핑퐁 버퍼","임시 렌더 타깃"]
status: active
checked_at: "2026-12-12"
---

# Why use a large triangle for post-processing?

## Guidance

Use a viewport-covering primitive and the UVs for the covered viewport. Alternate separate read and write targets across dependent passes.

## Applicability and exceptions

Check the viewport and input texture dimensions independently. Compare measured GPU time before choosing pixel or compute execution.

## Checks

For unit viewport coordinates, (0,0), (2,0), (0,2) cover the square. Check a labeled grid before and after both passes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.1 · pp. 513–521 · Figs. 12.1, 12.5
