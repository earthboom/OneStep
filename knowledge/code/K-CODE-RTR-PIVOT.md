---
id: K-CODE-RTR-PIVOT
title: "Why does a hinged part orbit the model origin?"
summary: "Move the pivot to the origin, rotate and move it back. Check the pivot and a point off the axis."
kind: reference
scope: "Affine model transforms using column vectors"
keywords: ["pivot","transform order","affine transform","homogeneous coordinates","TRS","shear","rigid transform","회전 중심","피벗","변환 순서","아핀 변환","동차 좌표","전단","강체 변환"]
status: active
checked_at: "2026-12-11"
---

# Why does a hinged part orbit the model origin?

## Guidance

Apply T(p) R T(−p) from right to left for a rotation about a pivot p. In homogeneous coordinates translation acts on positions with w = 1 and leaves displacements with w = 0 unchanged. A rigid transform preserves distances.

## Applicability and exceptions

Rotation and nonuniform scale generally do not commute. A shear can change angles. Check vector convention independently of storage order. Invert a sequence by applying the inverse operations in reverse order.

## Checks

A positive quarter turn about (2,1) in the xy plane with +Z as the axis leaves (2,1) fixed and sends (3,1) to (2,2).

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.1 · pp. 57–66, 69 · Figs. 4.1–4.4 · Eq. 4.9

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence) for the inputs and outputs. No GPU measurements were made.
