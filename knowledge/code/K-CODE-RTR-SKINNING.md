---
id: K-CODE-RTR-SKINNING
title: "Does a joint collapse because of binding or blending?"
summary: "Check the bind pose first. Then isolate the volume loss caused by blending rotated positions."
kind: reference
scope: "Skeletal animation with linear blend skinning and rigid bone transforms"
keywords: ["skinning","vertex blending","inverse bind matrix","bind pose","bone weights","LBS","DQS","candy wrapper","스키닝","정점 블렌딩","역바인드 행렬","바인드 포즈","뼈 가중치","이중 쿼터니언"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-VERTEX]
---

# Does a joint collapse because of binding or blending?

## Guidance

For each bone convert the rest vertex through its inverse bind matrix, apply the current bone transform and blend the resulting positions in a common space. Standard linear blend skinning uses nonnegative weights summing to one.

## Applicability and exceptions

Even correct bindings can produce folding or a candy wrapper twist. Dual quaternion skinning can reduce collapse yet introduce bulges. Per-vertex centers of rotation are another option.

## Checks

Recover rest vertices in the bind pose. Test one bone at full weight, then twist two bones with equal influence and inspect the joint radius.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §4.4 · pp. 84–88 · Figs. 4.11–4.13 · Eq. 4.59

Source review only. The checks above are proposed exercises.
