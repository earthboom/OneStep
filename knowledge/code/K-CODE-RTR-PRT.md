---
id: K-CODE-RTR-PRT
title: "Can baked light respond to changes in intensity?"
summary: "Store how the scene responds to each unit input and combine those responses in linear space."
kind: reference
scope: "Fixed geometry and materials with lighting in a known basis"
keywords: ["PRT","precomputed radiance transfer","transfer function","relighting","사전 계산 광 전달","광 전달 함수","재조명","조명 선형성"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RADIOSITY]
---

# Can baked light respond to changes in intensity?

## Guidance

Choose source and receiver bases independently. A scalar receiver needs less data than a matrix mapping incident directions to outgoing coefficients.

## Applicability and exceptions

Moving occluders can invalidate transport. An input outside the chosen basis is only approximated.

## Checks

Compare a direct two-patch solve with 0.7 and 0.2 times the independent unit solutions before tone mapping.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.5.3 · pp. 478–484 · Figs. 11.25–11.26 · Eq. 11.36

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
