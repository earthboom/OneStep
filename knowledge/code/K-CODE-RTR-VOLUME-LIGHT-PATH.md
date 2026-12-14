---
id: K-CODE-RTR-VOLUME-LIGHT-PATH
title: "Which paths attenuate single-scattered volume light?"
summary: "Use separate visibility and transmittance from the light to the sample, and transmittance from the sample to the camera."
kind: reference
scope: "Single-scattering volumetric lighting"
keywords: ["in-scattering path","out-scattering","volume light visibility","secondary volume ray","안쪽 산란 경로","바깥쪽 산란","볼륨 광원 가시성","볼륨 이차 광선"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-OPTICAL-DEPTH]
---

# Which paths attenuate single-scattered volume light?

## Guidance

At each view sample combine light visibility, light-side transmittance, phase and scattering coefficient. Apply accumulated view-side transmittance.

## Applicability and exceptions

Background surface radiance also has its own full view-path transmittance. Sampling both light and view segments can multiply cost.

## Checks

Place an opaque blocker only between a light and the fog and inspect the light-side visibility separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.1.2–14.1.3 · pp. 592–595 · Figs. 14.3–14.6 · Eqs. 14.2–14.5
