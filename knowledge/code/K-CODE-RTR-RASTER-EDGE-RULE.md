---
id: K-CODE-RTR-RASTER-EDGE-RULE
title: "Why does a sample on a shared triangle edge write once?"
summary: "Use consistent edge equations and a shared-edge tie-breaker in the coordinate convention of the rasterizer."
kind: reference
scope: "Fixed-point samples, top-left rule and coarse raster tests"
keywords: ["top-left rasterization rule","triangle edge equation increment","shared edge sample ownership","guard-band clipping rasterizer","래스터화 톱레프트 규칙","삼각형 변 함수 증분","공유 변 샘플 소유권","래스터 가드 밴드 클리핑"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-COVERAGE, K-CODE-RTR-CLIPPING]
---

# Why does a sample on a shared triangle edge write once?

## Guidance

Evaluate edge signs at the intended sample. Advance an edge equation by its coefficients for grid steps. Apply the target's tie-breaker on a zero edge value.

## Applicability and exceptions

Signs depend on winding and screen coordinate orientation. A coarse tile passing each edge test can still contain no covered sample.

## Checks

Render adjacent triangles covering a square with the diagonal on pixel centers. Verify one owner per sample. Test clipping separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.1 · pp. 993–998 · Figs. 23.1–23.4 · Eqs. 23.1–23.3
