---
id: K-CODE-RTR-BOUNDING-VOLUME-FIT
title: "How do you choose an enclosing volume for an intersection workload?"
summary: "Balance conservative fit against build, update, storage and testing cost for the expected queries."
kind: reference
scope: "AABB, k-DOP, enclosing sphere, hull and OBB construction"
keywords: ["bounding volume fit","Ritter Welzl enclosing sphere","k-DOP extremal points","PCA OBB construction","경계 볼륨 밀착도","리터 웰츨 경계 구","k-DOP 극점","PCA OBB 생성"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BVH-TRAVERSAL]
---

# How do you choose an enclosing volume for an intersection workload?

## Guidance

Use extrema for fixed axes. For spheres or oriented boxes, compare candidate centers or axes and fit against all source vertices before using the bound.

## Applicability and exceptions

PCA axes can yield a loose box. A tight convex hull can cost more to build and query. Update cost matters for dynamic bounds.

## Checks

Verify each point is contained after a fit or update. Then measure traversal and accepted candidates on representative views or collisions.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.3 · pp. 948–953 · Figs. 22.7–22.9
