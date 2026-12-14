---
id: K-CODE-RTR-MOTION-SHUTTER
title: "How long is the blur for a 40-pixel frame displacement?"
summary: "For constant screen velocity scale the displacement by exposure duration over frame interval."
kind: reference
scope: "Camera and object motion during a shutter interval"
keywords: ["motion blur shutter","shutter exposure time","motion blur span","relative screen motion","모션 블러 셔터","셔터 노출 시간","블러 길이","화면 상대 운동"]
status: active
checked_at: "2026-12-12"
---

# How long is the blur for a 40-pixel frame displacement?

## Guidance

Use the relative screen displacement. Confirm the shutter interval and placement relative to the rendered frame.

## Applicability and exceptions

Relative motion can vanish when the camera tracks the object. Sparse accumulation can leave multiple visible silhouettes.

## Checks

With frame time 1/60 s and exposure 1/120 s, 40 px per frame gives a 20 px full span.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.5 · pp. 536–540 · Figs. 12.17–12.19

[Chapter 12 CPU example](../sources.md#src-rtr4-study-evidence).
