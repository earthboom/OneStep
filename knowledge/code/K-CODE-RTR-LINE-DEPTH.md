---
id: K-CODE-RTR-LINE-DEPTH
title: "How do technical illustrations distinguish visible, hidden and haloed lines?"
summary: "Use surface depth for occlusion and wider depth-only line geometry for crossing gaps."
kind: reference
scope: "CAD-style lines, obscured edges and haloed crossings"
keywords: ["obscured line rendering","haloed line rendering","wireframe depth prepass","line z bias","가려진 선 렌더링","선 교차부 헤일로","와이어프레임 깊이 프리패스","선 깊이 바이어스"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BARYCENTRIC-WIREFRAME]
---

# How do technical illustrations distinguish visible, hidden and haloed lines?

## Guidance

Draw filled-surface depth first. Draw visible edges, then optionally draw edges farther than surface depth in an obscured style with depth writes off. A wider depth-only quad can mask the rear stroke at a crossing.

## Applicability and exceptions

Match all comparisons to the active depth convention. Excess bias can expose hidden edges. Overlapping halo quads can eat strokes near a shared vertex.

## Checks

Cross two strokes at different depths and separately join two at a vertex. Check that only the farther line breaks at the crossing and that the joint remains readable.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.4.1–15.4.3 · pp. 673–675 · Figs. 15.24–15.25
