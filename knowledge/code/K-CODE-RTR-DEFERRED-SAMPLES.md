---
id: K-CODE-RTR-DEFERRED-SAMPLES
title: "When must a deferred pass shade more than one MSAA sample?"
summary: "Share a shade where surface samples agree. Evaluate separately where covered samples represent different surfaces."
kind: reference
scope: "Deferred surface layers, antialiasing, and sample-frequency lighting"
keywords: ["deferred MSAA edge classification","G-buffer sample frequency","per sample deferred shading","deferred transparency layers","디퍼드 MSAA 경계 분류","지버퍼 샘플 빈도","샘플별 디퍼드 셰이딩","디퍼드 투명 레이어"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DEFERRED-GBUFFER, K-CODE-RTR-MSAA]
---

# When must a deferred pass shade more than one MSAA sample?

## Guidance

Decide how the geometry pass preserves material and depth at edges. Use depth, normal, coverage or stencil classification to mark pixels that need multiple lighting evaluations.

## Applicability and exceptions

Deferred sample storage and lighting can increase memory and work independently. One visible opaque layer per sample does not provide the behind-surface data needed for blending transparent layers.

## Checks

Compare edges and intersections to a per-sample reference. Inspect stored samples and count pixels selected for extra lighting.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.1 · pp. 887–888 · Table 20.1, p. 904
