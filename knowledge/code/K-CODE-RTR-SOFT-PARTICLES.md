---
id: K-CODE-RTR-SOFT-PARTICLES
title: "How can a smoke billboard blend into a wall?"
summary: "Use the gap between the opaque surface and the particle in a common linear depth space to fade intersections."
kind: reference
scope: "Soft particles, alpha cutout coverage and depth testing"
keywords: ["soft particles","particle depth fade","particle cutout geometry","sprite overdraw","소프트 파티클","파티클 깊이 페이드","파티클 컷아웃","스프라이트 오버드로"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BILLBOARD-ORIENTATION]
---

# How can a smoke billboard blend into a wall?

## Guidance

Read opaque scene depth and fade opacity as the visible depth gap shrinks. Fit cutout geometry more tightly if transparent fringe dominates overdraw.

## Applicability and exceptions

Near-plane popping needs separate handling. Smooth opacity transitions and verify the effect at multiple view distances.

## Checks

Particle depth 5.00 and wall depth 5.05 with a 0.20 fade range gives a linear fade factor of 0.25.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.6.2 · pp. 556–559 · Figs. 13.8–13.10

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
