---
id: K-CODE-RTR-LIGHT-OCCLUSION
title: "Why can two half-covered sources make different highlights?"
summary: "A blocker removes particular incident directions and those directions carry different BRDF weights."
kind: reference
scope: "Partial visibility of area sources and distant environments"
keywords: ["light leakage","directional visibility","partial occlusion","emission profile","IES profile","빛샘","방향별 가시성","부분 차폐","발광 분포","IES 프로파일"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-AREA-LIGHT]
---

# Why can two half-covered sources make different highlights?

## Guidance

Compute visibility inside the weighted lighting sum. Inspect direct, diffuse environment and specular environment contributions independently.

## Applicability and exceptions

A scalar shadow fraction can be adequate for nearly constant weights. The angular emission profile alone does not define the source surface or its optical center.

## Checks

Two equal regions contribute 0.9 and 0.1. Cover either one and the visible fraction stays 0.5 while the response changes by a factor of nine.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §10.7 · pp. 433–435 · Figs. 10.46–10.47 · §10.1 · Eq. 10.1

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
