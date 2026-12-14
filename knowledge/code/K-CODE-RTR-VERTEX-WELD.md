---
id: K-CODE-RTR-VERTEX-WELD
title: "Which duplicate positions can share a render vertex?"
summary: "Unify the full render attribute tuple and choose positional welding separately for topology."
kind: reference
scope: "Triangle soup import and conversion to a single GPU index"
keywords: ["vertex welding","triangle soup indexing","vertex attribute tuple","OBJ separate indices","정점 용접","삼각형 수프 인덱싱","정점 속성 튜플","OBJ 분리 인덱스"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VERTEX]
---

# Which duplicate positions can share a render vertex?

## Guidance

Hash the defining attributes of each corner or remap its separate source indices to one render index. Keep explicit UV, normal and tangent seams when attributes differ.

## Applicability and exceptions

A loose positional tolerance may merge nearby parts. Sharing topology across a seam does not require sharing a render record.

## Checks

A box with hard face normals has 8 unique positions and 24 position-normal records. Check both counts after import.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.3.1 and §16.4.5 · pp. 691, 703

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).
