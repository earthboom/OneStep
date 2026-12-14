---
id: K-CODE-RTR-CLOTH
title: "How do weave and sheen affect cloth differently?"
summary: "Separate spatial weave detail from fiber-direction reflection and soft edge response."
kind: reference
scope: "Empirical, microfacet and micro-cylinder cloth models"
keywords: ["cloth BRDF","sheen","velvet","Kajiya-Kay","micro-cylinder","직물 BRDF","잔섬유 광택","벨벳","미세 원통","날실과 씨실"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MICROFACET]
---

# How do weave and sheen affect cloth differently?

## Guidance

Inspect the bare BRDF before adding weave textures. Use an inverted distribution for velvet-like response or fiber tangent models for thread direction.

## Applicability and exceptions

A view-only rim may violate reciprocity. A wrap-lighting expression may already include the lighting cosine. Check the energy assigned to sheen.

## Checks

Hold the weave fixed while changing sheen width, then rotate only the thread direction under a fixed light.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §9.10 · pp. 356–359 · Figs. 9.42–9.43 · Eqs. 9.70–9.75

Source review only. The checks above are proposed exercises.
