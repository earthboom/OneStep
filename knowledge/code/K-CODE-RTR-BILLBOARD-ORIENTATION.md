---
id: K-CODE-RTR-BILLBOARD-ORIENTATION
title: "Why does an axial tree billboard flatten from above?"
summary: "Its vertical axis remains in world space, so projected height approaches zero near an overhead view."
kind: reference
scope: "Screen-aligned, viewpoint-oriented and axis-constrained cards"
keywords: ["screen-aligned billboard","viewpoint-oriented billboard","axial billboard","billboard basis","billboard pole fallback","화면 정렬 빌보드","시점 지향 빌보드","축 정렬 빌보드","빌보드 외적","빌보드 수직 시점"]
status: active
checked_at: "2026-12-12"
---

# Why does an axial tree billboard flatten from above?

## Guidance

Choose the axis to preserve. Build the orthogonal axes from cross products and handle an almost parallel up and view.

## Applicability and exceptions

A stable pole fallback prevents orientation jumps but projected height still shrinks. Near overhead views may need another view or mesh LOD.

## Checks

In the chapter's orthographic comparison, view elevation 75 degrees gives axial height 25.9 percent and view-facing height 100 percent.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.6.1–13.6.3 · pp. 551–561 · Figs. 13.4–13.7, 13.11–13.12 · Eqs. 13.2–13.4

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
