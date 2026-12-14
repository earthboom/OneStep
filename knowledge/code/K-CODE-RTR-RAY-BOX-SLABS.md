---
id: K-CODE-RTR-RAY-BOX-SLABS
title: "Why can a ray cross every slab yet miss the box?"
summary: "A solid hit needs simultaneous membership in every slab within the requested ray parameter interval."
kind: reference
scope: "Slab intervals for ray, segment, AABB or OBB"
keywords: ["ray box slab method","ray AABB parallel slab","ray box entry exit interval","ray OBB local space","광선 상자 슬랩 방식","AABB 평행 슬랩 검사","광선 상자 진입 이탈 구간","광선 OBB 로컬 공간"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-RAY-PARAMETER-RANGE, K-CODE-RTR-BOUNDING-VOLUME-FIT]
---

# Why can a ray cross every slab yet miss the box?

## Guidance

Intersect the axis intervals with the query range. A parallel axis keeps the range if the origin is within the slab and rejects the query otherwise.

## Applicability and exceptions

Inside starts distinguish overlap from the next surface exit. Fast reciprocal paths must handle zero directions, boundary arithmetic and conservative rounding.

## Checks

Check separated intervals, zero directions, endpoints and a finite cutoff. The local study script compares small closed queries to an exact rational reference.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §22.7 · pp. 959–962 · Fig. 22.12 · Eq. 22.10 · [CPU slab check](../sources.md#src-rtr4-study-evidence) · [PBRT](https://pbr-book.org/4ed/Shapes/Managing_Rounding_Error)
