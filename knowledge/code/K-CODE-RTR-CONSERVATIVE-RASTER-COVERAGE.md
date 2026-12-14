---
id: K-CODE-RTR-CONSERVATIVE-RASTER-COVERAGE
title: "When should rasterization include every touched pixel or only fully covered pixels?"
summary: "Choose outer coverage for retaining possible hits and inner coverage for proving full coverage."
kind: reference
scope: "Overestimated and underestimated conservative rasterization"
keywords: ["outer conservative rasterization","inner conservative rasterization","overestimated pixel coverage","underestimated pixel coverage","외부 보수 래스터화","내부 보수 래스터화","과대 픽셀 커버리지","과소 픽셀 커버리지"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RASTER-EDGE-RULE, K-CODE-RTR-TRIANGLE-BOX-VOXEL]
---

# When should rasterization include every touched pixel or only fully covered pixels?

## Guidance

Retain touched pixels when testing candidates, and require full coverage when the result must certify an occluder. Check device-supported coverage features and precision bounds.

## Applicability and exceptions

Outer coverage can include extra pixels. Inner coverage can omit small or edge triangles. Degenerate primitives and sample masks follow API-specific rules.

## Checks

Compare the coverage modes on subpixel triangles, exact corner contact and a full pixel. Verify consumers use the correct error direction.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.1.2 · pp. 1001–1002 · Fig. 23.7 · [D3D12 documentation](https://learn.microsoft.com/en-us/windows/win32/direct3d12/conservative-rasterization)
