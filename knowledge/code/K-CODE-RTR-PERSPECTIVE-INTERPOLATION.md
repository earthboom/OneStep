---
id: K-CODE-RTR-PERSPECTIVE-INTERPOLATION
title: "Which quantities must be interpolated linearly for perspective-correct attributes?"
summary: "Interpolate attribute over w and reciprocal w, then divide. Interpolate post-divide depth directly in screen space."
kind: reference
scope: "Screen-space barycentrics and perspective-correct varyings"
keywords: ["perspective varying interpolation","linear interpolate a over w","screen linear projected depth","perspective barycentric normalization","원근 보정 varying 보간","속성 나누기 w 보간","화면 선형 투영 깊이","원근 무게중심 정규화"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-COVERAGE, K-CODE-RTR-RAY-TRIANGLE-HIT]
---

# Which quantities must be interpolated linearly for perspective-correct attributes?

## Guidance

Derive screen-linear weights from edge values, divide them by each vertex w, and normalize by their sum for ordinary varyings.

## Applicability and exceptions

Projected z/w already contains the divide. When multiplying the normalized-weight construction by a common product of w values, use the same factor on every term.

## Checks

For endpoint values 4 and 6 with w equal to 1 and 3, check a screen midpoint of 4.5. Verify the equal-w limit and expected linear depth.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.1.1 · pp. 998–1001 · Figs. 23.5–23.6 · Eqs. 23.4–23.11
