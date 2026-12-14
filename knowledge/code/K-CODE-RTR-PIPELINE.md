---
id: K-CODE-RTR-PIPELINE
title: "Trace a frame through the graphics rendering pipeline"
summary: "Follow the data from scene submission to geometry, sample coverage and pixel processing. A bottleneck limits sustained throughput when work overlaps."
kind: reference
scope: "Chapter 2 functional model of real-time rasterization"
keywords: ["graphics rendering pipeline","application stage","primitive","geometry processing","bottleneck","frame time","throughput","렌더링 파이프라인","애플리케이션 단계","기본 도형","지오메트리 처리","병목","프레임 시간","처리량"]
status: active
checked_at: "2026-12-11"
---

# Trace a frame through the graphics rendering pipeline

## Guidance

The application stage updates the scene and submits primitives such as points, lines and triangles. Geometry processing transforms vertices and prepares attributes. Rasterization locates covered samples. Pixel processing computes candidate colors and combines them with buffer contents. In the waffle maker example, moving the lid changes its transform while the base retains its own transform.

## Applicability and exceptions

These functional stages can overlap across different work items. A GPU may split or combine stages. Frame time measures a duration, while throughput measures completed work per unit of time. Hardware costs depend on the actual workload.

## Checks

When both the lid and base rotate, compare their submitted transforms first. For a speed issue, time the stages under the same workload before naming a bottleneck.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§2.1–2.2, 2.6 · pp. 12–14, 25–27 · Fig. 2.2. [Author corrections](https://www.realtimerendering.com/corrigenda.html) · 14. The text and figures were checked against the corrections. The diagnostic steps are proposed exercises without runtime measurements.
