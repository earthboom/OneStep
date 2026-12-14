---
id: K-CODE-RTR-VERTEX-REUSE
title: "How can triangle order improve GPU vertex reuse without changing geometry?"
summary: "Group triangles that reference nearby shared vertices, then align vertex records to first use."
kind: reference
scope: "Offline triangle ordering and vertex-fetch remapping"
keywords: ["ACMR","vertex cache optimization","vertex fetch remap","triangle order locality","평균 캐시 미스 비율","정점 캐시 최적화","정점 읽기 재매핑","삼각형 순서 지역성"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-INDEXED-MESH]
---

# How can triangle order improve GPU vertex reuse without changing geometry?

## Guidance

Reorder triangle indices for local vertex reuse within each draw. Then reorder vertex records by first reference, updating the indices. Evaluate overdraw separately.

## Applicability and exceptions

An LRU or FIFO model compares locality. Real hardware can reuse vertices in batches. Preserve visibility ordering and triangle-associated metadata where needed.

## Checks

The same 1,152 grid triangles give ACMR 1.0417 in row order and 2.9566 when shuffled under an LRU-12 model. Verify shader invocations and frame cost with a GPU capture.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.4.3–16.4.5 · pp. 699–705

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).

[Kerbl et al., Revisiting the Vertex Cache](https://www.tugraz.at/fileadmin/user_upload/Institute/ICG/Downloads/team_steinberger/Publications/ShadingRate.pdf#page=1).
