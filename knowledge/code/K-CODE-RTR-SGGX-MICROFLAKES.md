---
id: K-CODE-RTR-SGGX-MICROFLAKES
title: "What can a filtered foliage volume retain across LOD changes?"
summary: "It can retain directional scattering and attenuation from many unresolved elements."
kind: reference
scope: "Microflake and SGGX representations of thin complex geometry"
keywords: ["SGGX microflake","microflake volume","filtered foliage volume","SGGX 마이크로플레이크","방향성 미세 판","볼륨 수목 LOD"]
status: active
checked_at: "2026-12-12"
---

# What can a filtered foliage volume retain across LOD changes?

## Guidance

Represent oriented flakes in a volume and filter volumetric material properties for coarser detail levels.

## Applicability and exceptions

Raw binary occupancy loses small directional features. This representation has its own integration and filtering costs.

## Checks

Compare original geometry, unfiltered voxels and filtered directional material over a camera distance sweep.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.8 · pp. 648–649 · Fig. 14.53
