---
id: K-CODE-RTR-LENS-FLARE
title: "Why does a lens flare linger when its source vanishes?"
summary: "Source visibility may be sampled or consumed one frame later than the rendered geometry."
kind: reference
scope: "Light-linked billboard and image-driven lens flare"
keywords: ["lens flare","flare occlusion","lens ghost","radial flare filter","렌즈 플레어","플레어 가시성","렌즈 고스트","태양 플레어"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-FULLSCREEN-PASS]
---

# Why does a lens flare linger when its source vanishes?

## Guidance

Attenuate source-driven flares with the visible fraction. Inspect source position, depth and the frame the visibility represents.

## Applicability and exceptions

Image-driven flares can arise from bright reflections and emitters. A previous-frame occlusion query trades a stall for latency.

## Checks

Move an opaque edge over a light and inspect the visibility factor and flare intensity frame by frame.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §12.3 · pp. 524–526 · Figs. 12.7–12.8
