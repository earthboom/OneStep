---
id: K-CODE-RTR-AREA-LIGHT
title: "Why can a smooth object have a broad highlight?"
summary: "The apparent extent of the emitter sets a footprint whose edges the material can blur."
kind: reference
scope: "Finite sources reflected by a glossy surface"
keywords: ["area light","angular size","highlight shape","representative point","glossy material","면광원","광원의 각크기","하이라이트 모양","대표점","광택 재질"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-GGX]
---

# Why can a smooth object have a broad highlight?

## Guidance

Compare the light's angular width with the BRDF lobe. Integrate directional contributions across the light. A point near the reflection ray can approximate a strong contribution if the result is rescaled.

## Applicability and exceptions

A peak is generally different from the average. Raising material roughness can erase the sharp boundary of a large source and change reflections from unrelated lights.

## Checks

Hold facing irradiance and exposure fixed. Compare 2 and 24 degree half angles at roughness 0.10, then raise roughness to 0.60.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§10.1–10.1.1 · pp. 377–386 · Figs. 10.3–10.10 · Eqs. 10.1–10.3, 10.11

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
