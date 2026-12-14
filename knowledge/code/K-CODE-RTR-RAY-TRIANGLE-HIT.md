---
id: K-CODE-RTR-RAY-TRIANGLE-HIT
title: "What do t and the barycentric weights from a ray-triangle hit describe?"
summary: "A valid t gives the location on the ray. Barycentric weights describe the same point on the triangle and interpolate attributes."
kind: reference
scope: "Möller–Trumbore, culling and watertight triangle hits"
keywords: ["Möller Trumbore ray triangle","ray triangle barycentric hit","watertight triangle intersection","shared triangle edge ray leak","뮐러 트럼보어 광선 삼각형","광선 삼각형 무게중심 교점","틈 없는 삼각형 교차 검사","삼각형 공유 모서리 광선 누락"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RAY-PARAMETER-RANGE, K-CODE-RTR-VISIBILITY-BUFFER]
---

# What do t and the barycentric weights from a ray-triangle hit describe?

## Guidance

Solve the ray-triangle system, test barycentric inclusion and the query's t range, then interpolate the requested surface attributes. Apply the chosen winding rule when culling.

## Applicability and exceptions

Fixed determinant tolerances are scale sensitive. Shared-edge cracks can require consistent watertight triangle tests and conservative acceleration bounds.

## Checks

Test back faces, negative parameters, degenerate geometry and both triangles at a shared edge or vertex.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.8 · pp. 962–966 · Figs. 22.13–22.14 · Eqs. 22.11–22.16 · [Woop et al.](https://jcgt.org/published/0002/01/05/)
