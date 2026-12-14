---
id: K-CODE-RTR-RADIANCE
title: "Should surface radiance fall with camera distance?"
summary: "Keep source-to-surface spreading separate from transport along a clear viewing ray."
kind: reference
scope: "A resolved surface point with fixed lighting and viewing direction in a clear homogeneous medium"
keywords: ["radiometry","radiance","irradiance","radiant flux","radiant intensity","solid angle","방사측정학","방사휘도","방사조도","방사속","방사강도","입체각","카메라 거리 감쇠"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-LIGHT-FALLOFF]
---

# Should surface radiance fall with camera distance?

## Guidance

Flux is power. Irradiance measures incident power per area, intensity measures power per solid angle, and radiance uses both projected area and solid angle. Outgoing radiance along the viewing ray is the shading target.

## Applicability and exceptions

Changing the light distance, angle, medium, pixel coverage or exposure changes the comparison. An incoming direction in the book points toward the source.

## Checks

A 100 cd point light gives 100, 25 and 6.25 lux at normal incidence at 1, 2 and 4 m. Then hold that light still and move only the camera.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §8.1.1 · pp. 267–270 · Table 8.1 · Fig. 8.2

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
