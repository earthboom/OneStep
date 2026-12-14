---
id: K-CODE-RTR-SPECULAR-PREFILTER
title: "Why does a rough reflection look wrong with ordinary mips?"
summary: "A specular mip encodes a chosen angular response and needs a matching roughness convention."
kind: reference
scope: "Radially symmetric filtered environment probes"
keywords: ["prefiltered environment map","specular IBL","roughness mip","solid angle","importance sampling","환경 맵 사전 필터링","정반사 IBL","거칠기 밉","입체각","중요도 샘플링"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MIPMAP]
---

# Why does a rough reflection look wrong with ordinary mips?

## Guidance

Filter linear radiance across face edges, account for solid angle and normalize the weighted average. Record how roughness maps to mip indices and check the screen footprint separately.

## Applicability and exceptions

A simple image pyramid encodes image minification. Changing the probe without rebuilding its filtered data can leave stale reflections.

## Checks

Use a uniform map to check normalization. Move a bright patch across a face seam, then sweep roughness.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §10.5.1 · pp. 415–420 · Figs. 10.33–10.36 · Eq. 10.36

Source review only. The checks above are proposed exercises.
