---
id: K-CODE-RTR-SDF-GLYPHS
title: "How do SDF and MSDF textures keep scaled glyph outlines sharp?"
summary: "Interpolate signed distances and reconstruct coverage at the screen scale. Use RGB median decoding for standard MSDF."
kind: reference
scope: "Scalable glyph atlases, in-world labels and glyph outlines"
keywords: ["signed distance field font","MSDF glyph atlas","MTSDF alpha channel","glyph distance coverage","부호 거리장 글꼴","MSDF 글리프 아틀라스","MTSDF 알파 채널","글리프 거리 커버리지"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-GLYPH-RASTER]
---

# How do SDF and MSDF textures keep scaled glyph outlines sharp?

## Guidance

Convert distance around the encoded contour to coverage using the screen-space distance width. For MSDF sample linear RGB and use the median. MTSDF stores a true single-channel distance in alpha.

## Applicability and exceptions

Single-channel SDF can soften sharp corners. Check atlas padding, available distance range, tiny strokes and filtering under minification and oblique projection.

## Checks

The zero crossing between distances −0.25 and +0.75 lies a quarter of the way across the interval. Also test an acute vector corner at several display sizes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.5 · pp. 676–678 · Figs. 15.27–15.28

[Chapter 15 CPU example](../sources.md#src-rtr4-study-evidence).

[Green, distance field magnification](https://cdn.fastly.steamstatic.com/apps/valve/2007/SIGGRAPH2007_AlphaTestedMagnification.pdf).

[Chlumský et al., Multichannel Distance Fields](https://dcgi.fel.cvut.cz/wp-content/wpallimport-dist/publications/pdf/publications-2018-sloup-cgf-msdf-paper.pdf#page=5).

[msdfgen documentation](https://github.com/Chlumsky/msdfgen).
