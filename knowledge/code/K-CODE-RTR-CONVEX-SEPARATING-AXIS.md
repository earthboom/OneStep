---
id: K-CODE-RTR-CONVEX-SEPARATING-AXIS
title: "Which projections can prove two convex shapes are disjoint?"
summary: "A gap on one valid separating axis proves disjointness. Convex polyhedra require face normals and edge-pair cross directions."
kind: reference
scope: "Convex polyhedron SAT and conservative subsets"
keywords: ["separating axis test convex","edge cross edge separating axis","OBB SAT fifteen axes","temporal separating axis cache","볼록체 분리축 검사","모서리 외적 분리축","OBB SAT 15개 축","이전 프레임 분리축 캐시"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-CLIPPING]
---

# Which projections can prove two convex shapes are disjoint?

## Guidance

Project both shapes onto each usable axis and compare their full intervals. When doing repeated queries, try the last separating axis first.

## Applicability and exceptions

A restricted axis set can retain false positives. Handle concavity with other tests or convex parts. A zero cross product cannot separate shapes.

## Checks

Check face separation, edge-only separation, touch and nearly parallel edges. Verify recent-axis ordering preserves the result.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.2 · pp. 946–948 · Fig. 22.6 · §22.13.5 · pp. 980–981 · Fig. 22.23
