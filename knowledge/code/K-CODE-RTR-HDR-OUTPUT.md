---
id: K-CODE-RTR-HDR-OUTPUT
title: "Why can an HDR interface look too bright?"
summary: "Check UI reference white and the complete output path separately from scene exposure."
kind: reference
scope: "HDR output formats described in the fourth edition"
keywords: ["HDR10","scRGB","PQ","HLG","Rec. 2020","Rec. 2100","HDR output","HDR 출력","색역 매핑","기준 백색","최대 휘도","UI 눈부심"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-IMAGE-STATE]
---

# Why can an HDR interface look too bright?

## Guidance

Trace the application, compositor and display. Distinguish linear scRGB from PQ-encoded Rec. 2020 output. Specify the scale for reference white when compositing UI.

## Applicability and exceptions

The 10000 nit PQ ceiling is a signal limit. Display capability, internal remapping and supported paths vary. Gamut, bit depth and luminance range are separate properties.

## Checks

Keep the UI patch constant while changing scene exposure. Verify the output transfer, white level and any additional conversion by the presentation path.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.2.1 · pp. 281–283 · Fig. 8.12

Source review only. The checks above are proposed exercises.
