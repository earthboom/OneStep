---
id: K-CODE-RTR-NORMAL-MATRIX
title: "How do nonuniform scale and reflection affect mesh normals and winding?"
summary: "Preserve perpendicularity by applying the inverse transpose of the linear part to normals and the linear part to tangents."
kind: reference
scope: "Surface normals under invertible affine transforms"
keywords: ["normal matrix","inverse transpose","nonuniform scale","tangent vector","reflection","winding","법선 행렬","역전치","비균일 스케일","접선 벡터","반사 변환","정점 순서"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-VERTEX]
---

# How do nonuniform scale and reflection affect mesh normals and winding?

## Guidance

Transform a tangent by A and a normal by (A⁻¹)ᵀ. Normalize for lighting. Normalizing a vector after using the wrong matrix preserves the incorrect angle.

## Applicability and exceptions

Rotation alone works directly. A zero scale prevents inversion. Recompute a face normal from transformed edges only if the face still spans an area. A negative determinant also calls for a winding check.

## Checks

Stretch x by two for tangent (1,1) and normal (−1,1). Their transformed dot product is −3 using A on both and zero with the normal matrix.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§4.1.3–4.1.7 · pp. 62–69 · Fig. 4.6

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence) for the inputs and outputs. No GPU measurements were made.
