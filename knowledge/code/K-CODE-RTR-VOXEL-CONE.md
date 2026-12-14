---
id: K-CODE-RTR-VOXEL-CONE
title: "Why can cone tracing see through two partial blockers?"
summary: "Filtered occupancy loses the alignment of occluded regions across depth."
kind: reference
scope: "Voxelized indirect diffuse and specular illumination"
keywords: ["voxel cone tracing","VXGI","sparse voxel octree","voxel occupancy","복셀 원뿔 추적","복셀 콘 트레이싱","희소 복셀 옥트리","복셀 점유율"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-LIGHT-OCCLUSION]
---

# Why can cone tracing see through two partial blockers?

## Guidance

Match the lookup scale to the cone section. Gather front to back, reducing later contributions by remaining transmission.

## Applicability and exceptions

Narrow cones may expose voxel edges. A sparse hierarchy saves space but creates dependent lookups.

## Checks

Two layers each covering half give estimated transmission 0.25. Disjoint coverage leaves zero and identical coverage leaves 0.5.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.5.7, 11.6.3 · pp. 494–497, 503–504 · Figs. 11.34–11.35

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
