---
id: K-CODE-RTR-SSS-THICKNESS
title: "Why does backlighting brighten an ear more than a cheek?"
summary: "The thinner path has less extinction and can deliver transmitting or forward-scattered light."
kind: reference
scope: "Light-side thickness approximations for thin surfaces"
keywords: ["subsurface thickness map","translucent shadow mapping","backlit transmission thickness","피부 투과 두께","반투명 그림자 매핑","역광 두께 맵","귀 투과광"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-SSS-DIFFUSION]
---

# Why does backlighting brighten an ear more than a cheek?

## Guidance

Estimate entry and receiver distance in a consistent light-space convention or use baked local thickness. Combine with transmission and direction.

## Applicability and exceptions

A nearest depth may belong to another object or skip disjoint intervals. Local diffusion and across-object transmission have different inputs.

## Checks

Hold light direction fixed and compare thin and thick samples. Check object identity at the light-space entry.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§14.6.5–14.6.6 · pp. 637–640 · Figs. 14.45–14.46 · Eq. 14.30
