---
id: K-CODE-RTR-MULTIPLE-BOUNCE
title: "Why can a rough metal lose reflected energy?"
summary: "Single-bounce masking drops paths that could leave after another reflection."
kind: reference
scope: "GGX single-bounce diagnostic with unit Fresnel and normal incidence"
keywords: ["multiple scattering","multiple-bounce reflection","energy compensation","rough metal","white furnace","다중 반사","상호반사","에너지 보상","거친 금속","금속이 어두움"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-GGX]
---

# Why can a rough metal lose reflected energy?

## Guidance

Integrate the cosine-weighted outgoing BRDF. Hold Fresnel at one to isolate missing interreflection from material absorption. Check compensation against the remaining energy.

## Applicability and exceptions

Do not infer total energy from the highlight peak. Real colored metals absorb differently at each bounce. Check incident environment lighting too.

## Checks

With alpha 1 the single-bounce result is 1 minus ln 2, about 0.30685. This diagnostic uses a lossless hypothetical interface.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.7, 9.8.2 · pp. 334–336, 346–347 · Fig. 9.39 · Eqs. 9.56–9.60

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
