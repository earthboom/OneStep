---
id: K-CODE-RTR-LIGHT-Z-BINNING
title: "How can z-binning reduce three-dimensional light-list storage?"
summary: "Intersect a screen-tile list with a conservative interval of depth-sorted light IDs for the fragment's slice."
kind: reference
scope: "Factored XY light lists and one-dimensional Z bins"
keywords: ["light z-binning","depth sorted light IDs","tile list z-bin intersection","tiled light trees","조명 Z 비닝","깊이 정렬 광원 ID","타일 목록 깊이 빈 교집합","타일 조명 트리"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-CLUSTERED-LIGHT-LISTS]
---

# How can z-binning reduce three-dimensional light-list storage?

## Guidance

Sort lights by depth before assigning IDs. A bin retains the minimum and maximum ID of overlapping lights. During shading, intersect this interval with the XY tile light list.

## Applicability and exceptions

An ID between the extrema can survive without overlapping the slice. Tiled light trees retain per-light depth intervals and trade more structure for deeper rejection in some scenes.

## Checks

Compare to explicit cluster lists and exact receiver tests. Measure added per-fragment filtering, memory, and false positives as the light distribution changes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.4 · pp. 902–903 · Fig. 20.11
