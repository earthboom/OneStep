---
id: K-CODE-RTR-XR-EYE-PROJECTION
title: "What controls depth cues in a headset's two eye views?"
summary: "Use per-eye pose and field of view at the intended display time, while preserving physical scale and optical assumptions."
kind: reference
scope: "Per-eye projection, binocular disparity and optical focus"
keywords: ["XR per-eye projection","interpupillary distance IPD","vergence accommodation conflict","binocular disparity headset","XR 눈별 투영","동공 간 거리 IPD","폭주 조절 충돌","헤드셋 양안 시차"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-CLIPPING]
---

# What controls depth cues in a headset's two eye views?

## Guidance

Render each eye with its runtime-provided view pose and field of view. Keep the scene scale consistent with the tracking space. Compare disparities on known depths.

## Applicability and exceptions

On a fixed-focus display, changing depth by disparity leaves the optical focus fixed. Changing eye separation changes the rendered depth cue and can create a mismatch.

## Checks

Verify eye identity, per-eye projection bounds and transforms. Compare the motion of a nearby prop and sky during translation.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.2.3–21.3 · pp. 922–925 · Fig. 21.4
