---
id: K-CODE-RTR-PREMULTIPLIED
title: "Why does a filtered transparent edge turn dark?"
summary: "Filter colors weighted by alpha in linear light and match the blend factors to the stored representation."
kind: reference
scope: "Filtering and compositing translucent color data over a background"
keywords: ["premultiplied alpha","straight alpha","associated alpha","black fringe","double alpha","미리 곱한 알파","사전 곱셈 알파","일반 알파","검은 테두리","이중 알파"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ALPHA-ORDER]
---

# Why does a filtered transparent edge turn dark?

## Guidance

Straight RGB stores the original color. Premultiplied RGB already holds its contribution. In the latter case add the source RGB directly and scale the destination by one minus source alpha.

## Applicability and exceptions

Straight color can preserve editable source data. Converting back from premultiplied color is undefined at zero alpha. Check the actual sampling and blending path before changing the asset.

## Checks

For a white edge with alpha 0.4, premultiplied RGB is 0.4 per channel. Another source alpha multiplication reduces this to 0.16. Test on black and white backgrounds.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.5.3 · pp. 159–160 · Eq. 5.29

Source review only. The checks above are proposed exercises.
