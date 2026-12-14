---
id: K-CODE-RTR-PROGRESSIVE-MESH
title: "How does a progressive mesh refine a coarse model over time?"
summary: "Record reversible vertex splits and use correspondence to interpolate between detail levels."
kind: reference
scope: "Continuous polygonal LOD, progressive transmission and geomorphs"
keywords: ["progressive mesh","vertex split refinement","continuous mesh LOD","LOD geomorph","점진적 메시","정점 분할 상세화","연속 메시 LOD","LOD 지오모프"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-MESH-QEM]
---

# How does a progressive mesh refine a coarse model over time?

## Guidance

Store a coarse mesh plus edits that invert the simplification. Use correspondence to move vertices smoothly when transitioning between two levels.

## Applicability and exceptions

Attribute seams need correspondence too. Per-instance LOD changes may require distinct index states, and collapse history alone may order triangles poorly for reuse.

## Checks

Replay a vertex split and its reverse to check connectivity. Compare instantaneous LOD switching and a geomorph along the same camera path.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.5–16.5.1 · pp. 706–712 · Figs. 16.16–16.22

[Hoppe, Progressive Meshes](https://hhoppe.com/proj/pm/).
