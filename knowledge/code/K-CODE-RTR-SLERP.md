---
id: K-CODE-RTR-SLERP
title: "How do two orientations interpolate along a short rotation?"
summary: "Align quaternion signs for the shortest arc and check speed, camera roll and continuity separately."
kind: reference
scope: "Unit quaternions and animated orientation keys"
keywords: ["quaternion","SLERP","SQUAD","shortest arc","axis angle","antiparallel vectors","쿼터니언","구면 선형 보간","최단 회전","축각","정반대 방향"]
status: active
checked_at: "2026-12-11"
---

# How do two orientations interpolate along a short rotation?

## Guidance

q and −q encode one orientation. Negate one endpoint when their dot product is negative for shortest-path SLERP. A linear time parameter gives constant angular speed within that segment.

## Applicability and exceptions

Multiple segments can kink at a key. SQUAD uses control orientations to smooth the path. A level horizon or deliberate extra turns require additional intent. Opposite 3D directions require a perpendicular rotation axis for a half turn.

## Checks

Interpolate q to −q and check for a stationary orientation. Then inspect a three-key sequence on both sides of its middle key and track the camera up direction.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.3 · pp. 76–84 · Figs. 4.9–4.10 · Eqs. 4.52–4.58

Source review only. The checks above are proposed exercises.
