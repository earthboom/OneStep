---
id: K-CODE-RTR-IMAGE-STATE
title: "Can a linear buffer already contain tone-mapped colors?"
summary: "Identify what the image represents separately from how its values are encoded."
kind: reference
scope: "Intermediate buffers between scene shading and the display"
keywords: ["image state","scene-referred","display-referred","scene linear","display linear","장면 기준","디스플레이 기준","장면 선형","화면 선형","출력 인코딩"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SRGB]
---

# Can a linear buffer already contain tone-mapped colors?

## Guidance

Record the image reference, working primaries, transfer and scale for each pass. Perform physical light operations in linear scene space. Tone reproduction sets display targets before final encoding.

## Applicability and exceptions

Display-referred data can be linear. Decoding cannot restore clipped highlights or undo a many-to-one transform.

## Checks

Inspect the same sample before and after tone reproduction and again after encoding. Label which values refer to scene light and which refer to screen output.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.2.2 · pp. 283–286 · Figs. 8.13–8.14

Source review only. The checks above are proposed exercises.
