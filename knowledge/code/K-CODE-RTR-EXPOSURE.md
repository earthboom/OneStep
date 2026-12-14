---
id: K-CODE-RTR-EXPOSURE
title: "Why does a bright spot change the whole frame?"
summary: "Test the exposure statistic and separate a change of illumination from a change of subject reflectance."
kind: reference
scope: "Global exposure estimated from scene-referred light or pixel luminance"
keywords: ["auto exposure","exposure scale","luminance histogram","log average","gray card","자동 노출","노출 배율","휘도 히스토그램","로그 평균","회색 카드","밝기 흔들림"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-TONE-MAPPING]
---

# Why does a bright spot change the whole frame?

## Guidance

Scale scene-linear values before tone reproduction. Histograms enable median and percentile estimates. Consider fixed lighting references or region-specific exposure where appropriate.

## Applicability and exceptions

A robust pixel statistic still includes albedo. Previous-frame estimates can lag a cut. Gray-card mappings depend on the chosen transform.

## Checks

For 99 ones and one 10001, arithmetic mean is 101, geometric mean is about 1.096 and median is 1. Repeat with exposure locked.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.2.2 · pp. 285, 288–289

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
