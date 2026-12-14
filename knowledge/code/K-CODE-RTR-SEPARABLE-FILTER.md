---
id: K-CODE-RTR-SEPARABLE-FILTER
title: "When do two one-dimensional passes match a 2D blur?"
summary: "The weights must factor into horizontal and vertical weights with matching support and edge rules."
kind: reference
scope: "Discrete separable convolution"
keywords: ["separable filter","Gaussian kernel","paired bilinear taps","Gaussian blur taps","box filter","분리 가능 필터","가우시안 커널","선형 보간 표본 묶기","가우시안 필터","상자 필터"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FULLSCREEN-PASS]
---

# When do two one-dimensional passes match a 2D blur?

## Guidance

Normalize finite weights. Positive adjacent weights a and b can share a linear sample at b/(a+b) between their texel centers, with total weight a+b.

## Applicability and exceptions

A two-pass blur writes an intermediate buffer. Fewer texture lookups alone do not measure GPU execution time.

## Checks

The 5-by-5 unit-sigma kernel has center about 0.162103 and 5+5 taps match its 25-tap direct sum.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.1 · pp. 515–518 · Figs. 12.2–12.3 · Eq. 12.1

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
