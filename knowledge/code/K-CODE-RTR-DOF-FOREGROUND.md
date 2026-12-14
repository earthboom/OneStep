---
id: K-CODE-RTR-DOF-FOREGROUND
title: "Why is a blurred foreground still outlined sharply?"
summary: "A focus-plane pixel gathers little or nothing even when defocused foreground samples should extend over it."
kind: reference
scope: "Single-view depth-of-field reconstruction"
keywords: ["depth of field compositing","near-field blur","blurred foreground coverage","scatter as you gather","피사계 심도 합성","전경 흐림","전경 커버리지","심도 윤곽 끊김"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-CIRCLE-OF-CONFUSION]
---

# Why is a blurred foreground still outlined sharply?

## Guidance

Filter foreground premultiplied color and coverage together then composite it over the focused or far result. In scatter-as-you-gather test whether each sample footprint reaches the destination.

## Applicability and exceptions

Inspect missing hidden background and mixed-depth pixels. A one-layer input cannot determine all aperture views.

## Checks

At nine pixels outside the original disc, coverage goes from zero to about 0.223 in the chapter's CPU comparison.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.4 · pp. 532–536 · Figs. 12.13–12.16

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
