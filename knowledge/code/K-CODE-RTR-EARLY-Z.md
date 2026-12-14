---
id: K-CODE-RTR-EARLY-Z
title: "When can hidden fragments skip pixel shading?"
summary: "Early-Z can reject occluded work when visibility is known early enough and observable effects are preserved."
kind: reference
scope: "Depth-tested raster draws with an existing depth buffer"
keywords: ["Early-Z","early depth test","earlydepthstencil","output merger","depth output","조기 깊이 검사","출력 병합기","깊이 출력"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-VISIBILITY]
---

# When can hidden fragments skip pixel shading?

## Guidance

The output merger combines depth, stencil and blending operations in the logical pipeline. An early depth test can use the existing depth buffer to reject a hidden fragment before running an expensive pixel shader.

## Applicability and exceptions

Shader depth output, discard and unordered writes affect which early tests or updates are legal. Explicit earlydepthstencil requests early tests under API rules. Distinguish early rejection from committing a depth write.

## Checks

With the same camera and opaque geometry, compare front-to-back and back-to-front submission. Check final image, shader invocations and GPU time together.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §3.9 · p. 53 · [earlydepthstencil](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/sm5-attributes-earlydepthstencil)

Source review only. The checks above are proposed exercises.
