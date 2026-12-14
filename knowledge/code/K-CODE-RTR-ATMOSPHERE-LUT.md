---
id: K-CODE-RTR-ATMOSPHERE-LUT
title: "What does an atmosphere LUT provide beyond the visible sky?"
summary: "It can supply path transmission and scattered radiance for terrain, celestial bodies and the sky."
kind: reference
scope: "Parameterized sky and atmospheric scattering"
keywords: ["aerial perspective","atmosphere transmittance LUT","sky scattering LUT","sunset Rayleigh scattering","대기 원근법","대기 투과율 LUT","하늘 산란 LUT","노을 레일리 산란"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PHASE-FUNCTION]
---

# What does an atmosphere LUT provide beyond the visible sky?

## Guidance

Evaluate altitude and view direction for transmission. Scattering also depends on light direction and view-to-light geometry. Use the appropriate transport on surface and sky rays.

## Applicability and exceptions

Low-dimensional approximations can discard direction or planet shadow information. Updating a LUT can introduce latency.

## Checks

Compare a high and low sun and then look across the terrain at different distances. Inspect direct-light transmission separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.4.1 · pp. 613–616 · Figs. 14.22–14.24
