---
id: K-CODE-RTR-SKYBOX
title: "Why does a near wall painted into a skybox follow the camera?"
summary: "A direction-only skybox deliberately ignores camera translation."
kind: reference
scope: "Distant panoramas or cubemaps displayed as background"
keywords: ["skybox","skybox parallax","skybox depth test","cubemap face resolution","스카이박스","스카이박스 시차","하늘 깊이 검사","큐브 맵 면 해상도"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-ENVIRONMENT-MAP]
---

# Why does a near wall painted into a skybox follow the camera?

## Guidance

Keep sampling orientation in world space and remove translation. When drawn after opaque surfaces use far depth with the matching depth convention and disable depth writes.

## Applicability and exceptions

Nearby objects need positional information for parallax. A narrower FOV requires more texels over each cubemap face to retain detail.

## Checks

At 1920 pixels across, estimate a face width of 1920 for 90 degrees or about 3326 for 60 degrees.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.3 · pp. 547–549 · Fig. 13.2 · Eq. 13.1

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
