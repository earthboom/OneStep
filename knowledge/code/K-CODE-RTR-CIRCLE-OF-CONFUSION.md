---
id: K-CODE-RTR-CIRCLE-OF-CONFUSION
title: "What does the signed circle of confusion tell the shader?"
summary: "Its sign separates the focus sides and its magnitude sets the pixel footprint of a defocused point."
kind: reference
scope: "Depth-of-field defocus and bokeh filters"
keywords: ["circle of confusion","CoC radius","signed CoC","focal plane","aperture sampling","bokeh shape","착란원","CoC 반경","부호 있는 CoC","초점면","조리개 표본","보케 모양"]
status: active
checked_at: "2026-12-12"
---

# What does the signed circle of confusion tell the shader?

## Guidance

Use a consistent linear depth convention, focus distance and radius unit. Aperture shape controls the point footprint.

## Applicability and exceptions

Track which side is near, and whether a stored value is radius or diameter. Shape is visible in high-contrast out-of-focus spots.

## Checks

Sample two aperture positions. At focus depth 5 the projected locations match, while depths 2.5 and 10 shift in opposite directions.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.4 · pp. 527–532, 534–536 · Figs. 12.10–12.12, 12.15–12.16

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
