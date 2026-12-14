---
id: K-CODE-RTR-SUBSURFACE
title: "When does a diffuse BRDF suffice for subsurface scattering?"
summary: "Compare transport distance with shading footprint first, then with the size of surface irregularities."
kind: reference
scope: "Opaque dielectrics with internal scattering"
keywords: ["SSS","subsurface scattering","subsurface albedo","Oren-Nayar","Disney diffuse","retroreflection","표면하 산란","피하 산란","표면하 알베도","거친 확산","재귀반사"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-BRDF]
---

# When does a diffuse BRDF suffice for subsurface scattering?

## Guidance

Use a local model for unresolved transport. Rough diffuse effects become relevant when irregularities exceed the scatter distance. Budget energy between surface reflection and transmission.

## Applicability and exceptions

Diffuse and specular roughness can differ. Equation 9.63 depends on view through the half vector. A close-up may require neighboring entry points.

## Checks

Change only camera distance and inspect the spread across a sharp illumination boundary. Compare coupled and additive diffuse at grazing incidence.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.1.4, 9.9 · pp. 305–307, 347–355 · Figs. 9.14–9.15, 9.40–9.41 · Eqs. 9.61–9.69 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 351

Source review only. The checks above are proposed exercises.
