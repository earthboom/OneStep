---
id: K-CODE-RTR-HIZ-FARTHEST-DEPTH
title: "Why must a hierarchical depth cell retain the farthest sample?"
summary: "Prove that even the nearest part of the candidate is behind every covered cell, including gaps in the occluder."
kind: reference
scope: "Conservative hierarchical Z-based occlusion in standard and reverse depth"
keywords: ["hierarchical Z farthest depth","reverse Z Hi-Z reduction","occlusion mip footprint","Hi-Z background hole","계층적 Z 가장 먼 깊이","Reversed Z Hi-Z 축소","가림 컬링 밉 점유 영역","Hi-Z 가림막 빈 칸"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FRUSTUM-PLANE-MASK, K-CODE-RTR-VISIBILITY]
---

# Why must a hierarchical depth cell retain the farthest sample?

## Guidance

Reduce by farthest depth: max in standard Z or min in reversed-Z. Cover all mip texels overlapping the projection. Compare to a conservative nearest bound for the candidate.

## Applicability and exceptions

Near-plane crossing, non-power-of-two footprints, depth-space conventions and quantization need conservative treatment. A hole at the background depth prevents coarse rejection.

## Checks

For candidate 0.70, a full standard-Z tile with farthest 0.50 rejects it. Replacing one sample with background 1.00 retains it. Reversed-Z yields the same decisions.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.7.2 · pp. 846–850 · Figs. 19.22–19.23 · Eq. 19.5

[Chapter 19 CPU example](../sources.md#src-rtr4-study-evidence).

[Greene et al., Hierarchical Z-Buffer Visibility](https://www.cs.princeton.edu/courses/archive/spr01/cs598b/papers/greene93.pdf#page=1).
