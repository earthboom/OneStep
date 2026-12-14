---
id: K-CODE-RTR-XR-FOVEATED-SHADING
title: "Where should foveated rendering spend its shading samples?"
summary: "Allocate detail for the optical image and gaze footprint, accounting for tracking latency and peripheral stability."
kind: reference
scope: "Lens-matched sampling and fixed or gaze-tracked foveation"
keywords: ["gaze tracked foveated rendering","fixed foveation rendering","lens matched shading","radial density masking","시선 추적 중심와 렌더링","고정 중심와 렌더링","렌즈 매칭 셰이딩","방사형 밀도 마스킹"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-LENS-MASK-WARP, K-CODE-RTR-MSAA]
---

# Where should foveated rendering spend its shading samples?

## Guidance

Match sample density to the display warp and concentrate high quality at gaze or at a fixed center for a fixed profile. Use transitions and a sufficient high-quality footprint for motion.

## Applicability and exceptions

Coarse shading can flicker or lose contrast. Delayed gaze measurements can leave the fovea in a coarse region. Reconstruction may erode the savings.

## Checks

Compare static and moving gaze on thin lines, text and high contrasts. Measure shading plus reconstruction time and inspect the per-eye final view.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.3.1–21.3.2 · pp. 929–932 · Figs. 21.7–21.9 · [Patney et al.](https://research.nvidia.com/labs/rtr/publication/patney2016towards/)
