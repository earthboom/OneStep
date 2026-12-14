---
id: K-CODE-RTR-XR-STEREO-MULTIVIEW
title: "What work can stereo multiview share between the eyes?"
summary: "Share submissions and view-independent work where supported while preserving both eyes' projection and conservative coverage."
kind: reference
scope: "Stereo draw reduction and two-eye conservative culling"
keywords: ["instanced stereo multiview","stereo frustum union","single pass stereo submission","late pose culling margin","인스턴스드 스테레오 멀티뷰","양안 절두체 합집합","싱글 패스 스테레오 제출","늦은 포즈 컬링 여유"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-EYE-PROJECTION, K-CODE-RTR-FRUSTUM-PLANE-MASK]
---

# What work can stereo multiview share between the eyes?

## Guidance

Keep anything visible to either eye, accounting for pose updates between early culling and drawing. Compare instanced, multiview and sequential paths with equivalent view sizes.

## Applicability and exceptions

One API draw can still run view-dependent vertex and pixel work per eye. Distant mono and multi-GPU have separate compositing or transfer costs.

## Checks

Compare each eye to sequential reference images near the frustum and with late motion. Record draw count, vertex work and render time.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.3.1 · pp. 927–931 · Figs. 21.7–21.9
