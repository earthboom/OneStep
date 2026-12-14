---
id: K-CODE-RTR-VECTOR-IRRADIANCE
title: "When can a diffuse area source reduce to one direction?"
summary: "The normal dotted with vector irradiance gives the difference between front and back irradiance."
kind: reference
scope: "Lambertian receiver with a fully visible source of uniform chromaticity"
keywords: ["vector irradiance","spherical light","horizon clipping","wrap lighting","net irradiance","벡터 방사조도","구형 광원","지평선 절단","랩 조명","순 방사조도"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-LAMBERT]
---

# When can a diffuse area source reduce to one direction?

## Guidance

Sum radiance-weighted direction vectors with solid angle weights. If the source stays entirely above the tangent plane, the dot product gives front irradiance.

## Applicability and exceptions

Clip directions first if the light straddles the horizon. For an external point facing a uniform sphere use center distance d in E = π L (r/d)².

## Checks

At unit radius and radiance E/π is 0.25 at distance 2 and 0.0625 at distance 4. A uniform sky over the full sphere yields zero net but π per side.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §10.1 · pp. 379–382 · Figs. 10.5–10.6 · Eqs. 10.4–10.10 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 381

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
