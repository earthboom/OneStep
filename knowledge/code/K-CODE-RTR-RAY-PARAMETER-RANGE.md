---
id: K-CODE-RTR-RAY-PARAMETER-RANGE
title: "When does a computed line hit count for a ray or segment?"
summary: "Intersect the candidate with the query's valid parameter range and interpret t as distance only for a unit direction."
kind: reference
scope: "Line, ray and segment parameter contracts"
keywords: ["parametric ray range","ray t interval","ray direction normalization","closest hit range","매개변수 광선 범위","광선 t 구간","광선 방향 정규화","최근접 교차 범위"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BVH-TRAVERSAL, K-CODE-RTR-CLIPPING]
---

# When does a computed line hit count for a ray or segment?

## Guidance

Specify a closed or open interval as appropriate. For closest-hit searches, shrink the maximum t when a valid nearer surface is found.

## Applicability and exceptions

With direction equal to the difference of two endpoints, the finite segment spans t from 0 to 1. Re-normalizing a transformed direction changes its parameterization.

## Checks

Check a negative root, exact endpoint and a hit after the finite cutoff. Scale the direction and verify the world hit stays fixed when the range is converted.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.2 · pp. 943–944 · Fig. 22.1 · Eq. 22.1
