---
id: K-CODE-RTR-CAMERA-RELATIVE
title: "How can camera-relative coordinates reduce large-world vertex jitter?"
summary: "Subtract a nearby origin before narrowing to float32."
kind: reference
scope: "Real-time transforms at large absolute world coordinates"
keywords: ["camera-relative rendering","large world coordinate precision","floating origin jitter","float32 translation cancellation","카메라 상대 렌더링","대규모 월드 좌표 정밀도","플로팅 오리진 떨림","float32 평행이동 상쇄"]
status: active
checked_at: "2026-12-12"
---

# How can camera-relative coordinates reduce large-world vertex jitter?

## Guidance

Keep mesh vertices local and combine camera and object translations using enough precision before passing the small difference to the GPU. Keep related passes in a compatible origin convention.

## Applicability and exceptions

Subtracting values after rounding both to float32 cannot recover a detail that disappeared. Segmented worlds also need continuity when changing origins.

## Checks

Near 1,000 km from the origin, two float32 world coordinates 1 cm apart become equal in the test. Subtracting in float64 before the float32 cast preserves about 0.01 m.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.6 · p. 715

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).
