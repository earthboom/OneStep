---
id: K-CODE-RTR-DIRECTIONAL-OCCLUSION
title: "How can two points with identical AO see different colors?"
summary: "Scalar openness omits which parts of the environment are visible."
kind: reference
scope: "Directional environments and glossy lobes"
keywords: ["directional occlusion","bent normal","bent cone","ambient aperture","specular occlusion","방향별 차폐","굽은 법선","벤트 노멀","가시 원뿔","정반사 차폐"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-AMBIENT-OCCLUSION]
---

# How can two points with identical AO see different colors?

## Guidance

Store an average open direction, a cone, horizon angles or directional visibility. For a glossy response estimate overlap with the BRDF lobe.

## Applicability and exceptions

A single axis can miss separated openings. Guard against normalizing a zero vector in a closed region.

## Checks

With two equally weighted red and blue sectors and one blocked, scalar AO predicts purple while directional integration selects one color.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.3.1, 11.4 · pp. 448, 465–473 · Figs. 11.18–11.21 · Eqs. 11.10, 11.26–11.35 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 473

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
