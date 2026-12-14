---
id: K-CODE-RTR-RENDERING-EQUATION
title: "Why does a white object pick up the wall color?"
summary: "At a visible point, incident radiance can be the outgoing radiance of a nearby colored surface."
kind: reference
scope: "Surface transport in a clear medium"
keywords: ["rendering equation","global illumination","GI","light path","color bleeding","렌더링 방정식","전역 조명","간접광","빛의 경로","색 번짐"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ENVIRONMENT-LIGHT]
---

# Why does a white object pick up the wall color?

## Guidance

Trace a direction to the first hit and evaluate its output toward the receiver. A diffuse wall followed by the visible diffuse object gives the path LDDE.

## Applicability and exceptions

A visibility factor alone discards the color returning from a blocker. Compare radiance before display processing.

## Checks

Keep the object neutral and change only the wall albedo. Check visibility and indirect RGB separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.1 · pp. 437–441 · Figs. 11.1–11.2 · Table 11.1 · Eqs. 11.1–11.3

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
