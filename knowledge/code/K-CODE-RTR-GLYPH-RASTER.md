---
id: K-CODE-RTR-GLYPH-RASTER
title: "When do pixel alignment and subpixel layout affect glyph rendering?"
summary: "Rasterize glyphs for the target scale and use subpixel assumptions only when the display and compositing match."
kind: reference
scope: "Small screen-aligned text and glyph bitmap caching"
keywords: ["glyph hinting","subpixel text antialiasing","font bitmap atlas","pixel-aligned text stem","글리프 힌팅","텍스트 서브픽셀 안티앨리어싱","글꼴 비트맵 아틀라스","픽셀 정렬 글자 획"]
status: active
checked_at: "2026-12-12"
---

# When do pixel alignment and subpixel layout affect glyph rendering?

## Guidance

Hint outlines for small sizes where joining a stem to the grid helps. Cache bitmap coverage per raster scale and style.

## Applicability and exceptions

Subpixel antialiasing depends on display layout, orientation and how the result is composited. Rotation, background blending or rescaling can make fringes visible.

## Checks

Compare a one-pixel vertical stem aligned to one column against half coverage in two columns. Test text again after rotating or scaling its layer.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.5 · pp. 675–677 · Figs. 15.26–15.27
