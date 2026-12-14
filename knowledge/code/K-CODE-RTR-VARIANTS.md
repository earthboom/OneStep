---
id: K-CODE-RTR-VARIANTS
title: "Should a material option use a branch or a shader variant?"
summary: "Group inputs by update frequency and compare runtime register cost with the cost of compiling combinations."
kind: reference
scope: "Material templates, shader features and draw-wide parameters"
keywords: ["material system","material instance","shader variant","ubershader","dynamic branching","compile time switch","머티리얼 시스템","머티리얼 인스턴스","셰이더 변형","동적 분기","컴파일 옵션"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-WAVES]
---

# Should a material option use a branch or a shader variant?

## Guidance

Instances may share one program. One material may need several programs across passes. Use a uniform for a value shared within a draw. Consider specializing a rare heavy feature out of the common program.

## Applicability and exceptions

A branch shared by a draw can avoid divergence yet still increase register use. Independent compile-time flags multiply potential combinations. Register usage and occupancy are distinct.

## Checks

Compare generated variants, register usage, occupancy and GPU time on the same scene. Separate the compile-time light capacity from the runtime active count.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.3 · pp. 117, 122–130 · Fig. 5.13 · [Author corrections](https://www.realtimerendering.com/corrigenda.html) · p. 128

Source review only. The checks above are proposed exercises.
