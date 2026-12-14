---
id: K-CODE-RTR-OCT-NORMALS
title: "How do two encoded values represent a full 3D unit normal?"
summary: "Project the direction onto an octahedron and fold its hemispheres into a square."
kind: reference
scope: "Fixed-rate vertex and G-buffer normal encoding"
keywords: ["octahedral normal encoding","oct normal angular error","SNORM normal packing","packed tangent frame","팔면체 법선 인코딩","팔면체 법선 각도 오차","SNORM 법선 패킹","접선 프레임 압축"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-TANGENT-SPACE]
---

# How do two encoded values represent a full 3D unit normal?

## Guidance

Store two signed normalized coordinates and unfold and normalize after decoding. Test both hemispheres and retain the handedness when separately compressing a tangent frame.

## Applicability and exceptions

Measure angular error and observe glossy highlights. Quantized rotation frames need explicit handedness for mirrored UVs. Check the actual packed buffer stride.

## Checks

In a 10,000-vector CPU sample, nearest oct SNORM8x2 has mean angular error 0.339° and sampled maximum 0.915°. SNORM16x2 reduces those values to 0.00131° and 0.00349°.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.6 · pp. 714–715 · Fig. 16.23

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).

[Cigolle et al., Independent Unit Vectors](https://jcgt.org/published/0003/02/01/paper-lowres.pdf).
