---
id: K-CODE-RTR-MORPH
title: "Why does adding a brow pose weaken a smile?"
summary: "Add weighted deltas to a neutral mesh. Normalizing independent expression weights can suppress an existing expression."
kind: reference
scope: "Additive morph targets with corresponding vertices"
keywords: ["morph target","blend shape","vertex correspondence","difference pose","pose-space deformation","모핑","모프 타깃","블렌드 셰이프","정점 대응","표정 가중치","포즈 공간 변형"]
status: active
checked_at: "2026-12-11"
---

# Why does adding a brow pose weaken a smile?

## Guidance

Match vertex identities first. Subtract the neutral mesh from each target, scale each displacement independently and add the results to the neutral mesh once.

## Applicability and exceptions

Negative weights and extrapolation can be intentional. Verify the asset convention. Pose-space deformation can add shape corrections driven by the skeleton.

## Checks

Set all weights to zero, reproduce one target at weight one, then add an eyebrow-only target. Its zero mouth deltas should leave the smile unchanged.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.5 · pp. 87–91 · Figs. 4.14–4.16 · Eq. 4.61

Source review only. The checks above are proposed exercises.
