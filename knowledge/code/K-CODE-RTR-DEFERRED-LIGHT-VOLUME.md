---
id: K-CODE-RTR-DEFERRED-LIGHT-VOLUME
title: "When may a deferred light volume skip a visible surface?"
summary: "Keep the visible surface only as a candidate when it could lie inside the light's effective volume."
kind: reference
scope: "Per-light proxy bounds for deferred lighting"
keywords: ["deferred light volume","light proxy geometry","light sphere screen bounds","per light depth overlap","디퍼드 조명 볼륨","조명 프록시 기하","점광원 화면 경계","광원 깊이 겹침"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DEFERRED-GBUFFER, K-CODE-RTR-FRUSTUM-PLANE-MASK]
---

# When may a deferred light volume skip a visible surface?

## Guidance

Begin with a conservative screen bound. A projected ellipse or an enclosing mesh can further restrict work. A light can be skipped when the closest surface depth does not overlap the light volume along the pixel ray.

## Applicability and exceptions

A hit on a conservative proxy still requires an exact light test. Verify front and back limits when the camera enters the volume or it intersects the near plane.

## Checks

Compare with full-screen light evaluation at the volume silhouette, inside the proxy, and on surfaces in front of and behind it.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §20.1 · pp. 885–887
