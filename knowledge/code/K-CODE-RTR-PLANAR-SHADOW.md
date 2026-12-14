---
id: K-CODE-RTR-PLANAR-SHADOW
title: "Why does a projected shadow land on the wrong surface?"
summary: "Clip the caster to the space between light and receiver. Limit the projection to the receiving surface."
kind: reference
scope: "Planar projection and silhouette textures on designated receivers"
keywords: ["planar shadow","projection shadow","antishadow","drop shadow","shadow receiver","평면 그림자","투영 그림자","역그림자","드롭 섀도","수광면"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-LIGHT-TEXTURE]
---

# Why does a projected shadow land on the wrong surface?

## Guidance

Intersect a ray through each caster vertex with the plane. Restrict finite floors with a stencil. A silhouette texture can follow a curved surface if the application knows the ordering.

## Applicability and exceptions

Vertices beyond the light can invert the shadow. A silhouette alone cannot distinguish a nearer receiver from one behind the blocker or resolve self-shadowing.

## Checks

A light at (0,6) through (2,2) reaches the floor at (3,0). Move a receiver in front of the caster to expose a missing depth test.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§7.1–7.2 · pp. 225–230 · Figs. 7.3–7.6

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
