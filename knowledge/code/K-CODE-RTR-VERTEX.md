---
id: K-CODE-RTR-VERTEX
title: "Why can a mesh look smooth or creased at the same vertex position?"
summary: "Separate the position that determines shape from the vertex normal that controls shading across an edge."
kind: reference
scope: "Standard vertex inputs and vertex shading of triangle meshes"
keywords: ["input assembler","instancing","vertex shader","vertex normal","crease","clip space","입력 조립기","인스턴싱","정점 셰이더","정점 법선","모서리 음영","클립 공간"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-CLIPPING]
---

# Why can a mesh look smooth or creased at the same vertex position?

## Guidance

The input assembler combines streams into vertex inputs. Instancing reuses a mesh with per-instance values. A vertex shader processes a vertex independently and typically produces its clip space position and shading attributes. Different normals at a common position can represent a crease by splitting the vertex.

## Applicability and exceptions

Normals affect the perceived surface. Changing vertex positions can alter the silhouette. Conventional vertex shading keeps the vertex count fixed.

## Checks

Inspect the silhouette and wireframe, then compare the normals and indices on both sides of the edge. For repeated objects also check instance transforms.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §3.5 · pp. 42–44 · Figs. 3.7–3.8

Source review only. The checks above are proposed exercises.
