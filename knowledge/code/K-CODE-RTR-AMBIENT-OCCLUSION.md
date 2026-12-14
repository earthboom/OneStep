---
id: K-CODE-RTR-AMBIENT-OCCLUSION
title: "Why does a fully open hemisphere return only half brightness?"
summary: "The book's kA is cosine-weighted openness. For uniform solid-angle samples multiply the mean of visibility times cosine by two."
kind: reference
scope: "Diffuse ambient illumination before local occlusion"
keywords: ["ambient occlusion","AO","cosine sampling","Malley method","AO normalization","주변광 차폐","앰비언트 오클루전","코사인 샘플링","AO 정규화","가림 계수"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-IRRADIANCE-MAP]
---

# Why does a fully open hemisphere return only half brightness?

## Guidance

Divide the integral by π and account for the uniform hemisphere density 1/(2π). With cosine-weighted directions average visibility directly.

## Applicability and exceptions

The factor of two follows from Eq. 11.8 and the sampling measure. It is missing in the printed uniform estimate in Eq. 11.14. Check whether the buffer stores openness or its complement.

## Checks

An open hemisphere returns 1. The half nearest the normal returns 0.75 and the complementary half 0.25.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.3.1, 11.3.4, 11.3.7 · pp. 446–448, 451, 463–465 · Eqs. 11.8, 11.14, 11.25

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
