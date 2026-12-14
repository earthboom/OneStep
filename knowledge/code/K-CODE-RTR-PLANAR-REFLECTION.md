---
id: K-CODE-RTR-PLANAR-REFLECTION
title: "How can a flat mirror show objects outside the main image?"
summary: "Render a reflected view and clip geometry behind the mirror plane."
kind: reference
scope: "Planar reflective surfaces with a second scene view"
keywords: ["planar reflection","mirror camera","reflection clipping","mirror plane","평면 반사","거울 카메라","반사 클리핑","거울 평면"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ENVIRONMENT-LIGHT]
---

# How can a flat mirror show objects outside the main image?

## Guidance

Reflect camera position and orientation consistently. Use the mirror as a clipping plane and check face winding.

## Applicability and exceptions

Each additional view costs scene work. Separate planar geometry is needed for each distinct mirror plane in this simple setup.

## Checks

For the line y=0 and eye (0,2), the virtual eye (0,-2) sees target (3,1) through x=2 on the mirror.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.6.4 · pp. 504–505 · Fig. 11.39 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 505

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
