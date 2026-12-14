---
id: K-CODE-RTR-FROXEL-INTEGRATION
title: "Why does a fog volume brighten when the step size changes?"
summary: "Integrate attenuation within each slab and apply all earlier slabs' transmittance to its contribution."
kind: reference
scope: "Front-to-back integration of a piecewise constant source and extinction"
keywords: ["froxel integration","analytic slab integration","accumulated transmittance","volumetric sampling step","프록셀 적분","구간 해석 적분","누적 투과율","볼륨 샘플 간격"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VOLUME-LIGHT-PATH]
---

# Why does a fog volume brighten when the step size changes?

## Guidance

Compute t=exp(-sigma*ds) and segment scattering q*(1-t)/sigma. Add prior_T times this contribution, then multiply prior_T by t.

## Applicability and exceptions

As sigma approaches zero use the limit q*ds. The printed Eq. 14.16 omits prior transmittance on the new scattering term.

## Checks

Two one-meter slabs with sigma=1 and q=0.8 give scattering 0.691732 and transmittance 0.135335.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.3.2 · pp. 607–613 · Figs. 14.18–14.21 · Eqs. 14.15–14.16 · [Hillaire, Listing 2](https://media.contentapi.ea.com/content/dam/eacom/frostbite/files/s2016_pbs_frostbite_sky_clouds.pdf#page=39)

[Chapter 14 CPU example](../sources.md#src-rtr4-study-evidence).
