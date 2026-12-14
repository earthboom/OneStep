---
id: K-CODE-RTR-FIXED-VIEW-CACHE
title: "Which buffers let a moving object pass behind a cached fence?"
summary: "Restore both the color and the depth of the static scene before drawing the moving object."
kind: reference
scope: "Fixed camera and reusable static scene rendering"
keywords: ["fixed-view rendering","static color depth cache","progressive refinement","fixed-view relighting","고정 시점 렌더링","정적 색 깊이 캐시","점진적 정제","고정 시점 재조명"]
status: active
checked_at: "2026-12-12"
---

# Which buffers let a moving object pass behind a cached fence?

## Guidance

Cache the static view and draw dynamic geometry against saved depth. Retain object IDs or other attributes if editing needs them.

## Applicability and exceptions

Changes to scene lighting or camera can invalidate cached pixels. Dynamic shadows on cached surfaces need an update.

## Checks

Place the mover both behind and in front of the fence and compare restoring color alone with restoring color and depth.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.2 · pp. 546–547
