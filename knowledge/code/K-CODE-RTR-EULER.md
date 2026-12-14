---
id: K-CODE-RTR-EULER
title: "Why do extracted Euler angles jump at a stable orientation?"
summary: "Euler triples can represent the same orientation. Compare reconstructed axes and record rotation order."
kind: reference
scope: "Extracting rotations and constraining axes in animation tools"
keywords: ["Euler angles","gimbal lock","matrix decomposition","yaw","pitch","roll","arbitrary axis","오일러 각","짐벌 락","행렬 분해","요 각","피치","롤 각","임의 축 회전"]
status: active
checked_at: "2026-12-11"
---

# Why do extracted Euler angles jump at a stable orientation?

## Guidance

Specify local or fixed axes and the order. In Rz(roll) Rx(pitch) Ry(head), pitch of ±90 degrees couples the first and last rotations. A lost independent control is called gimbal lock.

## Applicability and exceptions

Separate shear, scale and reflection before treating an affine matrix as a rotation. A decomposition need not recover the authoring history. A known arbitrary axis can be aligned to a basis axis, rotated about and mapped back.

## Checks

Rebuild the rotation from the extracted angles and compare all three basis directions. Sweep across the singular pose and inspect the motion as well as the values.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.2 · pp. 70–76 · Figs. 4.7–4.8 · Eq. 4.21

Source review only. The checks above are proposed exercises.
