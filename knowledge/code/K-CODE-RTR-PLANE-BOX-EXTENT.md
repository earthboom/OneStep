---
id: K-CODE-RTR-PLANE-BOX-EXTENT
title: "How can a plane classify a box without visiting eight corners?"
summary: "Compute the center plane value and the projected half-extent to obtain the interval spanned by the entire box."
kind: reference
scope: "AABB and OBB projection against a plane"
keywords: ["plane box projected extent","plane AABB signed distance","plane OBB half lengths","box plane interval classification","평면 상자 투영 반폭","평면 AABB 부호 있는 거리","평면 OBB 축 반길이","상자 평면 구간 판정"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-BOUNDING-VOLUME-FIT]
---

# How can a plane classify a box without visiting eight corners?

## Guidance

Use the dot product of half-lengths with absolute normal components for AABBs. For OBBs, project the normal onto the three box axes first.

## Applicability and exceptions

Use the same plane scale for the center and extent. Distance units require a unit normal. Choose which side is outside and how to classify exact touches.

## Checks

Compare against the min and max plane values of all eight corners for rotated boxes, exact contact and both half-spaces.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.10 · pp. 970–972 · Fig. 22.18 · Eqs. 22.18–22.19
