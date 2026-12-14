---
id: K-CODE-RTR-XR-ROTATIONAL-TIMEWARP
title: "What can rotational timewarp correct in an already rendered XR frame?"
summary: "Use a newer orientation to remap old image rays and reduce orientation error near display."
kind: reference
scope: "Compositor rotational reprojection and missed display deadlines"
keywords: ["rotational timewarp","asynchronous timewarp headset","late orientation warping","VR judder reprojection","회전 타임워프","헤드셋 비동기 타임워프","늦은 방향 워프","VR 저더 재투영"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-MOTION-TO-PHOTON, K-CODE-RTR-XR-EYE-PROJECTION]
---

# What can rotational timewarp correct in an already rendered XR frame?

## Guidance

Apply the rotation delta between the rendered view and the intended display orientation. For a static view of an environment and rotation around one optical center, the ray mapping is independent of depth.

## Applicability and exceptions

Real eye centers can move when the head turns. Translation parallax, newly revealed image borders and old scene motion remain sources of error.

## Checks

Compare a pure rotation of a static scene to a fresh view, then add near objects and camera translation. Inspect frame reuse and visible borders.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.4.1–21.4.2 · pp. 935–938 · Fig. 21.12 · [CPU pinhole check](../sources.md#src-rtr4-study-evidence)
