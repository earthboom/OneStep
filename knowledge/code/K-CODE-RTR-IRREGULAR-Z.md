---
id: K-CODE-RTR-IRREGULAR-Z
title: "How does an irregular Z-buffer retain exact receiver positions?"
summary: "Bin camera-visible points in the light grid and test candidate triangles against those points."
kind: reference
scope: "Opaque hard shadows at sampled camera positions"
keywords: ["IZB","irregular z-buffer","conservative rasterization","frustum tracing","receiver list","불규칙 Z 버퍼","보수적 래스터화","절두체 추적","수광점 목록","접촉부 그림자"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADOW-MAP]
---

# How does an irregular Z-buffer retain exact receiver positions?

## Guidance

Conservatively rasterize occluders to visit every overlapped cell. Test both triangle coverage and depth for each receiver in its list.

## Applicability and exceptions

Long uneven lists increase thread divergence. Finer grids shorten lists while generating more fragments. Blend with PCSS for distant softness if appropriate.

## Checks

Use a triangle that misses a cell center but covers one receiver. Verify that only the covered point behind the triangle is blocked.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §7.9 · pp. 259–262 · Figs. 7.30–7.31

Source review only. The checks above are proposed exercises.
