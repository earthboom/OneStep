---
id: K-CODE-RTR-ENVIRONMENT-MAP
title: "Why is a reflected environment facing the wrong way?"
summary: "Match the incident vector sign, coordinate space, up axis and projection of the capture."
kind: reference
scope: "Ideal mirrors and conversion between environment projections"
keywords: ["environment map","cubemap","reflection vector","lat-long","MatCap","octahedral mapping","환경 맵","큐브 맵","반사 벡터","위경도 맵","팔면체 매핑","반사 방향"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ENVIRONMENT-LIGHT]
---

# Why is a reflected environment facing the wrong way?

## Guidance

For V pointing toward the camera use reflect(-V,N). With Z up use atan2(y,x) in the range −π to π and acos(z) for the polar angle. Check the texture origin and seam.

## Applicability and exceptions

A view-space MatCap follows the camera. A shared world cube map should keep its world axes. Pole texels in a lat-long image cover less solid angle.

## Checks

Label the six axis directions and inspect face boundaries. In a 360 by 180 lat-long map an equatorial texel covers about 114.6 times the solid angle of a first-row texel.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.4–10.4.4 · pp. 404–414 · Figs. 10.23–10.32 · Eqs. 10.28–10.35 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 407

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
