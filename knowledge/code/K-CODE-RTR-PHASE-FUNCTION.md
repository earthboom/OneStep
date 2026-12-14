---
id: K-CODE-RTR-PHASE-FUNCTION
title: "Why does forward scattering appear on the wrong side?"
summary: "The phase function's cosine sign depends on how the incident direction is defined."
kind: reference
scope: "Isotropic and anisotropic volume phase functions"
keywords: ["Henyey-Greenstein","HG phase function","Schlick phase function","forward scattering sign","위상 함수","헤니 그린스타인","슐릭 위상 함수","전방 산란 부호"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-OPTICAL-DEPTH]
---

# Why does forward scattering appear on the wrong side?

## Guidance

For a light travel direction dotted with the outgoing direction, forward scattering has cosine +1. Confirm the HG or Schlick denominator matches that convention.

## Applicability and exceptions

A vector from the sample toward the light has the opposite sign. Phase functions integrate to one over solid angle.

## Checks

For HG g=0.6 the forward-to-backward ratio is 64 when the travel convention uses forward cosine +1.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.1.4 · pp. 595–599 · Figs. 14.7–14.10 · Eqs. 14.6–14.11 · [PBRT phase conventions](https://www.pbr-book.org/3ed-2018/Volume_Scattering/Phase_Functions)

[Chapter 14 CPU example](../sources.md#src-rtr4-study-evidence).
