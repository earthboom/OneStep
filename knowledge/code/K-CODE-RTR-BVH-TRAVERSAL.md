---
id: K-CODE-RTR-BVH-TRAVERSAL
title: "When can a bounding volume hierarchy skip a whole subtree?"
summary: "Reject a node only when its enclosing bound misses the query or cannot improve the current closest hit."
kind: reference
scope: "Bounding volume traversal and dynamic refitting"
keywords: ["bounding volume hierarchy traversal","BVH refit versus rebuild","nearest hit pruning","temporal bounding volume","경계 볼륨 계층 순회","BVH 리핏과 재구성","최근접 교차 가지치기","시간적 경계 볼륨"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-RENDER-CPU-LOCALITY]
---

# When can a bounding volume hierarchy skip a whole subtree?

## Guidance

Make each bound enclose all relevant subtree geometry. Traverse near candidates first for a closest-hit query. Track refit, reinsertion and rebuild costs separately.

## Applicability and exceptions

Node overlap and poor quality increase traversal cost. A refit can become loose after movement. Scene ownership and spatial grouping can use different structures.

## Checks

Compare accelerated and brute-force hits for static and moving geometry, then compare visited node counts and end-to-end time.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.1.1, §19.1.4–19.1.5 · pp. 819–821, 827–830 · Figs. 19.2, 19.7–19.8
