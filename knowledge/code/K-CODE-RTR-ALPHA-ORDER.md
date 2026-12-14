---
id: K-CODE-RTR-ALPHA-ORDER
title: "Why does reversing transparent layers change RGB but leave alpha unchanged?"
summary: "Over weights the front color first. The remaining background fraction multiplies across layers regardless of order."
kind: reference
scope: "Ordinary source-over or front-to-back under in linear light"
keywords: ["opacity","alpha to coverage","over operator","under operator","blend order","stochastic transparency","불투명도","알파 투 커버리지","알파 합성","투명 정렬","합성 순서","확률적 투명도"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-VISIBILITY]
---

# Why does reversing transparent layers change RGB but leave alpha unchanged?

## Guidance

Draw opaque surfaces first. Conventional over typically tests their depths, disables transparent depth writes and draws far to near. Under accumulates the front layer first and retains alpha. Divide accumulated premultiplied RGB by nonzero output alpha only to recover straight color.

## Applicability and exceptions

Mesh sorting can fail for intersections. If samples already encode coverage, use opacity at covered samples without scaling by coverage again. Colored transmission needs separate treatment.

## Checks

Red at 0.6 in front of blue at 0.7 gives premultiplied RGB (0.60,0,0.28). Reverse them for (0.18,0,0.70). Both have alpha 0.88.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§5.5–5.5.1 · pp. 148–154 · Figs. 5.31–5.34 · Eqs. 5.24–5.26 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 153

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
