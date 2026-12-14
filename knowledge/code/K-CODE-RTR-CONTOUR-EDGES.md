---
id: K-CODE-RTR-CONTOUR-EDGES
title: "How do adjacent triangle faces identify a geometric contour?"
summary: "A shared edge is a contour candidate when one incident face is front-facing and the other is back-facing."
kind: reference
scope: "View-dependent geometric contours on meshes with adjacency"
keywords: ["contour edge extraction","adjacent face silhouette","geometric contour loops","suggestive contours","기하 윤곽 변 추출","인접 면 실루엣 판정","윤곽 루프","암시적 윤곽선"]
status: active
checked_at: "2026-12-12"
---

# How do adjacent triangle faces identify a geometric contour?

## Guidance

Use consistent winding and a common view direction convention. The product of the two face-normal dot products is negative at a sign change. Filter coplanar edges in advance where possible.

## Applicability and exceptions

Handle boundaries, nonmanifold edges and near-zero signs deliberately. A contour edge can be occluded. Suggestive contours add view-dependent interior cues.

## Checks

For dot products +0.3 and −0.2, mark a candidate. With +0.3 and +0.2, leave the edge unmarked. Test visibility in a subsequent step.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.2 and §15.2.4 · pp. 654–656, 665–668 · Figs. 15.4–15.5, 15.18 · Eq. 15.1
