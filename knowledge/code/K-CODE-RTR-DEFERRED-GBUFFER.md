---
id: K-CODE-RTR-DEFERRED-GBUFFER
title: "What should a deferred lighting pass read from the G-buffer?"
summary: "Store the visible surface parameters needed by later lighting and account for format, sample count, and pass traffic."
kind: reference
scope: "Deferred lighting pass and surface data layout"
keywords: ["deferred shading G-buffer","deferred material ID","geometry buffer layout","deferred buffer bandwidth","디퍼드 셰이딩 지버퍼","디퍼드 재질 ID","기하 버퍼 배치","지연 셰이딩 대역폭"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VISIBILITY, K-CODE-RTR-OCT-NORMALS]
---

# What should a deferred lighting pass read from the G-buffer?

## Guidance

Write depth and the visible surface's material parameters in a geometry pass. Apply lighting in a later pass. Choose encodings from the supported BRDF inputs and the required precision.

## Applicability and exceptions

The geometry pass can still sample a material that is later occluded. A fixed record constrains materials; IDs or feature masks can select alternative packing and decode paths.

## Checks

Inspect each attachment and compare a matching forward result on reference materials. Record bytes per sample and the reads and writes of the lighting passes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.1 · pp. 883–888 · Figs. 20.2–20.3
