---
id: K-CODE-RTR-BRDF
title: "Can a BRDF value exceed one?"
summary: "Test the cosine-weighted integral over outgoing directions for each incident direction."
kind: reference
scope: "Local non-emissive reflection in one hemisphere"
keywords: ["BRDF","SVBRDF","Helmholtz reciprocity","energy conservation","directional albedo","reflectance equation","양방향 반사 분포 함수","상반성","에너지 보존","방향 알베도","반사 방정식"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-RADIANCE]
---

# Can a BRDF value exceed one?

## Guidance

A BRDF is a density per steradian. With the incident direction fixed, integrate it against the outgoing cosine and solid angle. For reciprocity compare the BRDF with light and view exchanged.

## Applicability and exceptions

A sharp peak can exceed one. The integrated reflected fraction must stay at or below one. Final pixel colors include factors outside the BRDF.

## Checks

For a Lambertian reflectance of 0.6 the constant BRDF is about 0.191. Integrating it over the projected hemisphere returns 0.6.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.2–9.3 · pp. 307–315 · Figs. 9.16–9.18 · Eqs. 9.2–9.11

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
