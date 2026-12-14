---
id: K-CODE-RTR-STROKE-VISIBILITY
title: "Why do stylized contours need visible stroke intervals?"
summary: "Visible intervals give a brush stroke a path, endpoints and a stable phase through occlusion."
kind: reference
scope: "Stylized geometric contour strokes and visible stroke paths"
keywords: ["stroke visibility intervals","visibility atlas","contour stroke chain","stroke temporal coherence","붓획 가시 구간","가시성 아틀라스","윤곽 획 사슬","윤곽선 프레임 간 일관성"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-CONTOUR-EDGES]
---

# Why do stylized contours need visible stroke intervals?

## Guidance

Project contour candidates and sample visibility against scene depth, or recover visible edge IDs and connect their paths. Keep a stable arc-length origin where a stroke survives.

## Applicability and exceptions

A depth test can hide pixels while leaving brush endpoints and dash phase undefined. Splitting and merging paths needs a continuity rule.

## Checks

Move a small blocker across the middle of a dashed stroke. Check that the two emerging segments retain the expected pattern phase and cap behavior.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §15.2.4–15.2.5 · pp. 665–669 · Figs. 15.18–15.19
