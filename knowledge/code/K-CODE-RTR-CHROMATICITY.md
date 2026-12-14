---
id: K-CODE-RTR-CHROMATICITY
title: "Can two colors have the same xy but different brightness?"
summary: "Retain Y for luminance and state the RGB primaries and white point before interpreting a triplet."
kind: reference
scope: "Nonzero XYZ and transformations between defined linear color spaces"
keywords: ["colorimetry","CIE XYZ","xyY","chromaticity","color gamut","white point","D65","ACEScg","색채측정학","색도","색역","백색점","삼자극값","상대 휘도"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SRGB]
---

# Can two colors have the same xy but different brightness?

## Guidance

Normalize XYZ by its sum to find chromaticity. For linear sRGB or Rec. 709 the Y weights are 0.2126, 0.7152 and 0.0722. Decode nonlinear inputs first.

## Applicability and exceptions

Black has undefined xy. A chromaticity triangle omits the luminance dimension. A different working space may need different Y weights and white adaptation.

## Checks

XYZ (2,3,5) and (4,6,10) both give xy (0.2,0.3), while Y doubles. Neutral sRGB code 0.5 decodes to relative luminance near 0.214.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.1.3 · pp. 272–279 · Figs. 8.7–8.9 · Eqs. 8.1–8.3

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
