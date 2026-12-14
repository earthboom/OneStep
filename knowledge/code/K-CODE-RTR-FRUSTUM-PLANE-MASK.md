---
id: K-CODE-RTR-FRUSTUM-PLANE-MASK
title: "When can a frustum test be inherited by a BVH child?"
summary: "A child enclosed by its parent needs retesting only against inherited intersecting planes."
kind: reference
scope: "Hierarchical frustum culling with sphere and box bounds"
keywords: ["frustum plane masking","hierarchical frustum culling","sphere plane classification","BVH plane rejection","절두체 평면 마스킹","계층적 절두체 컬링","구 평면 안팎 판정","BVH 평면 가지치기"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BVH-TRAVERSAL, K-CODE-RTR-CLIPPING]
---

# When can a frustum test be inherited by a BVH child?

## Guidance

Classify against inward-facing planes, pruning a node if it lies wholly outside one plane. Pass a reduced bit mask for planes that still intersect.

## Applicability and exceptions

Store conservative parent bounds including deformation and motion as needed. Intersecting leaves can remain for ordinary clipping. Optimize for the actual fraction of culled nodes.

## Checks

For radius 1 and signed center distances −2, −1, 0, 1, 2 the classifications are outside, intersecting, intersecting, intersecting, inside under a strict rule.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.4 · pp. 835–837 · Fig. 19.14

[Chapter 19 CPU example](../sources.md#src-rtr4-study-evidence).
