---
id: K-CODE-RTR-PARALLAX
title: "Why does a brick wall look flat in profile despite detailed lighting?"
summary: "Choose normal variation, a view-dependent UV shift, a heightfield intersection or actual geometry according to the missing cue."
kind: reference
scope: "Height-based detail on rasterized surfaces viewed at oblique angles"
keywords: ["parallax mapping","parallax occlusion mapping","POM","relief mapping","ray marching","offset limiting","shell mapping","시차 매핑","시차 가림 매핑","패럴랙스","릴리프 매핑","레이 마칭","셸 매핑"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-TANGENT-SPACE]
---

# Why does a brick wall look flat in profile despite detailed lighting?

## Guidance

Simple parallax shifts UV by h times V.xy divided by V.z in the book's tangent-space convention. Offset limiting removes the division. POM marches to the first bracketed crossing and refines the hit before sampling material maps.

## Applicability and exceptions

Coarse steps can miss a narrow ridge. Self-shadowing needs extra visibility work. A pixel shader confined to the base triangles cannot fill an expanded silhouette. Consider displacement or shell geometry.

## Checks

With h = 0.04, horizontal view length 0.8 and V.z = 0.6, ordinary and limited offsets are about 0.0533 and 0.032. Compare the interior and outer contour separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §6.8 · pp. 214–220 · Figs. 6.37–6.42 · Eqs. 6.17–6.18

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
