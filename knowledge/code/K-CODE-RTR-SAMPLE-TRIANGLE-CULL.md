---
id: K-CODE-RTR-SAMPLE-TRIANGLE-CULL
title: "When can a small triangle be culled without changing coverage?"
summary: "Cull a triangle only if a conservative projected bound proves it cannot cover any active sample."
kind: reference
scope: "Subpixel triangle rejection and its limits relative to detail culling"
keywords: ["subpixel triangle culling","sample grid coverage test","small triangle AABB rounding","detail culling threshold","서브픽셀 삼각형 컬링","샘플 격자 커버리지 검사","작은 삼각형 AABB 반올림","세부 컬링 임계값"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-CLIPPING, K-CODE-RTR-MSAA]
---

# When can a small triangle be culled without changing coverage?

## Guidance

Compare the projected bound against sample locations. If one axis cannot contain any applicable sample, no sample can be covered.

## Applicability and exceptions

A screen-size omission threshold trades quality. MSAA offsets, conservative rasterization, clipping and rounded subpixel vertices alter the proof.

## Checks

Place a tiny triangle between adjacent sample centers and then directly over a center. Repeat with the actual multisample pattern.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.6 · pp. 839–840 · Fig. 19.17 · Eq. 19.4
