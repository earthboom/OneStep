---
id: K-CODE-RTR-LOD-SWITCH-HYSTERESIS
title: "How do you stop LOD switching back and forth near a threshold?"
summary: "Use different enter and exit thresholds, then bound the cost and duration of the visual transition."
kind: reference
scope: "Discrete LOD switching, dither transitions and geomorph comparisons"
keywords: ["LOD hysteresis thresholds","LOD crossfade budget","LOD popping transition","dithered LOD switch","LOD 히스테리시스 임계값","LOD 교차 페이드 비용","LOD 팝핑 전환","디더 LOD 전환"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-LOD-PROJECTED-ERROR, K-CODE-RTR-PROGRESSIVE-MESH]
---

# How do you stop LOD switching back and forth near a threshold?

## Guidance

Keep prior LOD state while the metric is inside a band. Use a bounded fade or blend if the change is still visible. Geomorph when geometry correspondence is available.

## Applicability and exceptions

Hysteresis reduces oscillation, and a blend addresses the look of each switch. Overlap can pay for two meshes; verify materials, shadows and motion.

## Checks

For the chapter's test size sequence, one 100 px comparison switches four times and a 90–110 px band switches twice.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.9.1–19.9.2 · pp. 854–864 · Figs. 19.29–19.36

[Chapter 19 CPU example](../sources.md#src-rtr4-study-evidence).
