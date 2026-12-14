---
id: K-CODE-RTR-OPTICAL-DEPTH
title: "How do optical depth and extinction determine transmitted light?"
summary: "Integrate extinction along the path and exponentiate its negative."
kind: reference
scope: "Background light traveling through participating media"
keywords: ["optical depth","Beer-Lambert law","extinction coefficient","single-scattering albedo","광학 깊이","비어 램버트 법칙","소멸계수","단일 산란 알베도"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-MEDIUM]
---

# How do optical depth and extinction determine transmitted light?

## Guidance

Use sigma_t = sigma_a + sigma_s in reciprocal world-distance units. Add optical depths and multiply transmittances for consecutive segments.

## Applicability and exceptions

Scattering out reduces the direct beam even when absorption is zero. Track radiance scattered toward the viewer separately.

## Checks

Extinction RGB (0.5, 1, 2) over one meter transmits approximately (0.607, 0.368, 0.135).

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.1.1–14.1.2 · pp. 590–593 · Table 14.1 · Figs. 14.1–14.4 · Eqs. 14.1–14.3

[Chapter 14 CPU example](../sources.md#src-rtr4-study-evidence).
