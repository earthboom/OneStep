---
id: K-CODE-RTR-LAMBERT
title: "Why is the diffuse term off by a factor of pi?"
summary: "Identify whether the light input is irradiance or the radiance of a facing white Lambertian reference."
kind: reference
scope: "Direct lighting and a Lambertian BRDF"
keywords: ["Lambert BRDF","diffuse normalization","incident cosine","light units","pi factor","램버트 BRDF","확산 정규화","입사 코사인","광원 단위","파이 계수"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-BRDF]
---

# Why is the diffuse term off by a factor of pi?

## Guidance

Multiply actual incident irradiance by albedo over pi. The book defines the directional light color using a white reference, introducing a compensating pi and the incident cosine.

## Applicability and exceptions

Do not apply a cosine twice if the received irradiance already includes it. Check upstream unit conversions and attenuation.

## Checks

With albedo 0.6, book light color 1 and 60 degrees from the normal, the result is 0.3.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§9.3–9.4 · pp. 313–316 · Eqs. 9.10–9.14

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
