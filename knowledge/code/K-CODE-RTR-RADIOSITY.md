---
id: K-CODE-RTR-RADIOSITY
title: "How does radiosity exchange energy between surfaces?"
summary: "Geometric form factors couple diffuse patches, with albedo controlling how much received light returns."
kind: reference
scope: "Diffuse patches in static geometry"
keywords: ["radiosity","form factor","diffuse patch","interreflection","라디오시티","형상 계수","확산 패치","상호 반사"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RENDERING-EQUATION]
---

# How does radiosity exchange energy between surfaces?

## Guidance

Combine emission with reflected contributions until the coupled system reaches equilibrium. Factor in distance, orientation, area and mutual visibility.

## Applicability and exceptions

A closed enclosure accounts for every departing direction. An open region can lose energy to its exterior.

## Checks

For equal areas, mutual factors 0.5, albedos 0.8 and 0.6 and inputs 0.7 and 0.2, verify the solution 0.88636 and 0.46591.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.2.1 · pp. 442–443 · Fig. 11.4 · Eqs. 11.4–11.5

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
