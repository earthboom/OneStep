---
id: K-CODE-RTR-PHOTOMETRY
title: "Which light unit belongs to the lamp, wall or display?"
summary: "Use lumens for total output, candelas for a direction, lux for received light and nits for luminance."
kind: reference
scope: "Photometric measures under a specified visual sensitivity function"
keywords: ["photometry","luminous flux","illuminance","luminous intensity","luminance","lumen","lux","candela","nit","측광학","광속","조도","광도","휘도","루멘","럭스","칸델라","니트"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RADIANCE]
---

# Which light unit belongs to the lamp, wall or display?

## Guidance

Weight the spectrum by visual sensitivity and apply the appropriate scale. A lux is a lumen per square metre. A nit is a candela per square metre.

## Applicability and exceptions

Electrical input power alone cannot determine light output. Even radiant watts need a spectral distribution for conversion. Dark-adapted sensitivity differs from daylight sensitivity.

## Checks

Check a display luminance specification against a wall illuminance reading. Identify which instrument measures incident light and which measures directional output.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.1.2 · pp. 271–272 · Fig. 8.4 · Table 8.2

Source review only. The checks above are proposed exercises.
