---
id: K-CODE-RTR-RESAMPLING
title: "Why does a fine pattern become a false stripe after minification?"
summary: "Filter out frequencies the coarser grid cannot represent before taking fewer samples."
kind: reference
scope: "Sampling, reconstruction and downsampling of spatial or temporal signals"
keywords: ["aliasing","Nyquist limit","resampling","low-pass filter","sinc","tent filter","box filter","moiré","앨리어싱","나이퀴스트 한계","재샘플링","저역 통과 필터","모아레","축소 필터"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-COVERAGE]
---

# Why does a fine pattern become a false stripe after minification?

## Guidance

A band-limited signal can be ideally reconstructed above twice its highest frequency. Box reconstruction holds nearby values, tent reconstruction interpolates and ideal sinc has infinite support. Halving the sampling rate stretches the sinc kernel horizontally by two.

## Applicability and exceptions

A discontinuous edge has no finite highest frequency. Exactly two samples per cycle can lose phase information. Once conflicting signals produce the same samples the original cannot be uniquely recovered.

## Checks

Compare direct decimation with low-pass filtering followed by decimation. Preserve the brightness of a constant patch and inspect a moving checkerboard for false patterns.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.4.1 · pp. 130–137 · Figs. 5.14–5.23 · Eq. 5.22 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · pp. 136–137

Source review only. The checks above are proposed exercises.
