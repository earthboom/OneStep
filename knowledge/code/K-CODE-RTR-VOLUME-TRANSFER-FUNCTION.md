---
id: K-CODE-RTR-VOLUME-TRANSFER-FUNCTION
title: "How can the same voxel density produce a different boundary color?"
summary: "A transfer function can use both density and the magnitude of its change."
kind: reference
scope: "Volume data visualization from scalar voxels"
keywords: ["volume transfer function","scalar field classification","density gradient magnitude","half-angle slicing","볼륨 전달 함수","스칼라장 분류","밀도 기울기 크기","반각 슬라이싱"]
status: active
checked_at: "2026-12-12"
---

# How can the same voxel density produce a different boundary color?

## Guidance

Map scalar and gradient magnitude to color and opacity. Accumulate slices or ray samples consistently.

## Applicability and exceptions

Gradient magnitude is sensitive to sampling scale and noise. Match the opacity convention to the spacing used for rendering.

## Checks

Compare the constant interior of a volume with a ramp crossing the same density value at a boundary.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.3.1 · pp. 605–607 · Figs. 14.15–14.17
