---
id: K-CODE-RTR-PCF
title: "What does PCF average?"
summary: "Compare each nearby depth to the receiver first, then weight the visibility results."
kind: reference
scope: "Filtering sampled hard-shadow tests"
keywords: ["PCF","percentage-closer filtering","comparison sampler","Poisson disk","shadow filtering","깊이 비교 필터링","비교 샘플러","포아송 원판","그림자 필터링","그림자 계단"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADOW-MAP]
---

# What does PCF average?

## Guidance

Use binary visibility for each tap. Bilinear weights depend on position. Rotating a Poisson pattern can exchange structured artifacts for noise.

## Applicability and exceptions

A fixed footprint ignores blocker separation. Wide kernels on sloped surfaces need extra care with bias.

## Checks

For depths 2, 2, 8, 8 and receiver 6, equal weights give 50% visibility. Comparing once against mean depth 5 gives 0%.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.5 · pp. 247–250 · Figs. 7.22–7.24

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
