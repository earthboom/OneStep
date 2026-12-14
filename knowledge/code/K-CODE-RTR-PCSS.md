---
id: K-CODE-RTR-PCSS
title: "Why is a shadow sharpest at contact?"
summary: "Estimate the blocker distance and widen the PCF footprint as the receiver separates from it."
kind: reference
scope: "PCSS with parallel planes and linear distances from the light"
keywords: ["PCSS","contact hardening","penumbra","umbra","blocker search","soft shadows","접촉 경화","반그림자","본그림자","가림체 탐색","부드러운 그림자"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-PCF]
---

# Why is a shadow sharpest at contact?

## Guidance

Average blocker depths only. Multiply light width by the receiver–blocker gap divided by the light-to-blocker distance. Convert the width to a radius in the target map.

## Applicability and exceptions

An empty search yields full visibility in this approximation. Widely separated blocker layers make one mean misleading. Raw perspective depth is unsuitable for this ratio.

## Checks

For light width 2 and receiver distance 12, blockers at 10, 8 and 6 give widths 0.4, 1 and 2. At contact the width vanishes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.6 · pp. 250–252 · Eq. 7.6 · Figs. 7.22, 7.25 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 251

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
