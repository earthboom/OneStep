---
id: K-CODE-RTR-LPV
title: "Why does a finer LPV shorten the reach of indirect light?"
summary: "Each propagation step crosses one neighboring cell, so reducing cell size also reduces world-space reach per step."
kind: reference
scope: "Iterative light propagation on regular grids"
keywords: ["LPV","light propagation volume","radiance injection","grid propagation","광 전파 볼륨","조명 주입","격자 전파","전파 거리"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SH-IRRADIANCE]
---

# Why does a finer LPV shorten the reach of indirect light?

## Guidance

Inject outgoing light from illuminated surfaces and propagate directional distributions. Compare grid sizes at equal world-space range.

## Applicability and exceptions

A propagation step is not a surface bounce. Coarse occlusion can cause leaks while repeated resampling can introduce streaks.

## Checks

Over 8 meters along an axis, 1-meter cells take 8 steps and half-meter cells take 16. Doubling resolution on all axes gives eight times the cells.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §11.5.6 · pp. 493–494 · Fig. 11.33 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 494

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
