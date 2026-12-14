---
id: K-CODE-RTR-ALPHA-COVERAGE
title: "Why does alpha-tested foliage disappear in smaller mips?"
summary: "Average alpha can stay constant as the fraction passing a threshold collapses. Compare coverage by level."
kind: reference
scope: "Masked leaves, cards and other cutout textures under minification"
keywords: ["alpha test","cutout","coverage preserving mipmaps","hashed alpha testing","foliage thinning","alpha threshold","알파 테스트","컷아웃","커버리지 보존","해시 알파 테스트","나뭇잎 사라짐","알파 임계값"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-MIPMAP]
---

# Why does alpha-tested foliage disappear in smaller mips?

## Guidance

Measure the fraction of texels passing the shader predicate. Adjust mip alpha or the threshold to approximate base coverage. Alpha-to-coverage converts opacity into a multisample mask.

## Applicability and exceptions

Equal alpha values can prevent an exact coverage match. Uniform U with discard if alpha < U passes with probability alpha. The prose below Eq. 6.11 reverses the discard probability. Color fringing needs a separate filtering check.

## Checks

At threshold 0.75, (0,1,1,0) passes 2 of 4 and (0.5,0.5) passes none. At alpha 0.3, 3,000 of 10,000 equally spaced midpoint thresholds pass.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §6.6 · pp. 202–208 · Figs. 6.26–6.31 · Eqs. 6.9–6.12 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 204

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
