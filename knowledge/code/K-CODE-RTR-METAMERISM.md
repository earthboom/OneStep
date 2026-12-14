---
id: K-CODE-RTR-METAMERISM
title: "Can matching white lights reflect differently from the same screen?"
summary: "A shared color match can hide spectral differences that matter when light meets a wavelength-selective material."
kind: reference
scope: "RGB approximations compared with spectral reflection"
keywords: ["spectral power distribution","SPD","metamerism","metameric failure","spectral reflectance","spectral rendering","분광 분포","조건등색","조건등색 불일치","분광 반사율","분광 렌더링","메타머"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RADIANCE]
---

# Can matching white lights reflect differently from the same screen?

## Guidance

Multiply illumination and reflectance at each wavelength before integrating against color-matching functions. Reducing both to RGB first discards spectral detail.

## Applicability and exceptions

Smooth spectra often work well in interactive RGB rendering. Widening the RGB gamut cannot reconstruct missing spectral information.

## Checks

In Fig. 8.10 compare the alignment of the screen reflectance peaks with the laser lines and with broad D65. The book gives roughly 80% versus under 20% reflection.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§8.1.1, 8.1.3–8.1.4 · pp. 270, 272–274, 279–280 · Figs. 8.3, 8.5–8.6, 8.10–8.11

Source review only. The checks above are proposed exercises.
