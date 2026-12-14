---
id: K-CODE-RTR-TOON-RAMP
title: "Where should toon shading quantize brightness?"
summary: "Quantize a chosen lighting or brightness signal through an authored ramp."
kind: reference
scope: "Cel shading and image posterization"
keywords: ["toon shading","cel shading ramp","toon lighting bands","hue-preserving posterization","툰 셰이딩","셀 셰이딩 램프","툰 명암 단계","색상 유지 포스터화"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TONE-MAPPING]
---

# Where should toon shading quantize brightness?

## Guidance

Use a diffuse light term for bands attached to lighting. Use an extra ramp coordinate for depth or view when the art calls for it.

## Applicability and exceptions

Quantizing RGB channels separately can change hue. Record whether final-color posterization takes place before or after exposure and tone mapping.

## Checks

With RGB (0.63, 0.37, 0.19), per-channel four-step rounding changes the hue from 24.55° to 0°. Quantizing HSV value alone preserves it in this example.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.1 · pp. 652–654 · Figs. 15.2–15.3

[Chapter 15 CPU example](../sources.md#src-rtr4-study-evidence).
