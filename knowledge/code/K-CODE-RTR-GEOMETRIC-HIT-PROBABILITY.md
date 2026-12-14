---
id: K-CODE-RTR-GEOMETRIC-HIT-PROBABILITY
title: "Why does ray BVH construction use surface area as a heuristic?"
summary: "For uniform orientations, the average orthographic projected area of a convex solid is one fourth of its surface area."
kind: reference
scope: "Geometric probability and ray bounding costs"
keywords: ["surface area heuristic ray probability","convex mean projected area","geometric mean width planes","ray hit probability bounds","표면적 휴리스틱 광선 확률","볼록체 평균 정사영 면적","평면 평균 투영 폭","경계 볼륨 광선 적중 확률"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BOUNDING-VOLUME-FIT]
---

# Why does ray BVH construction use surface area as a heuristic?

## Guidance

Use relative surface area to estimate ray admission where its direction assumptions are suitable. For uniform point containment compare volume. Plane hit rates relate to mean width.

## Applicability and exceptions

Real visibility or shadow queries can have strongly biased directions. Total time also depends on node traversal, primitive work and layout.

## Checks

Compare relative projected areas for a cube and a sphere, then record empirical node hit rates for the intended ray distribution.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.4 · pp. 953–954
