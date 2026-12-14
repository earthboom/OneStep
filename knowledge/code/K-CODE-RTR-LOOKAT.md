---
id: K-CODE-RTR-LOOKAT
title: "How can a LookAt view matrix be checked?"
summary: "Place the eye at the view origin and the target on negative Z under the stated convention."
kind: reference
scope: "Right-handed view space with a camera looking down negative Z"
keywords: ["LookAt","view matrix","camera basis","forward vector","cross product","dot product","뷰 행렬","카메라 기저","시선 벡터","외적","내적","카메라 좌표계"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-CLIPPING]
---

# How can a LookAt view matrix be checked?

## Guidance

For eye C and target L use v = normalize(L − C), r = normalize(v × upHint), u = r × v. Project P − C onto r, u and −v. Expanding the third component gives a translation term of +dot(v,C).

## Applicability and exceptions

Follow the corrected forward direction and cross product order. Coincident eye and target leave forward undefined. A parallel up hint cannot determine right. Change the basis for other view conventions.

## Checks

With C = (3,2,5), L = (1,4,−2) and up hint (0,1,0), the eye maps to zero and the target to approximately (0,0,−7.55).

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.1.6 · pp. 66–67 · Fig. 4.5 · Eq. 4.20 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 67

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence) for the inputs and outputs. No GPU measurements were made.
