---
id: K-CODE-RTR-SCREEN-REFLECTION
title: "Why does a reflection disappear at the screen edge?"
summary: "A screen-space ray can use only captured surfaces. Faster traversal cannot recreate an off-screen source."
kind: reference
scope: "Screen-space reflections and related screen-space diffuse effects"
keywords: ["SSR","SSGI","screen space reflections","Hi-Z","ray marching","화면 공간 반사","화면 공간 간접광","계층 깊이 버퍼","반사 끊김","광선 행진"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-REFLECTION-PROBE]
---

# Why does a reflection disappear at the screen edge?

## Guidance

Use screen-space steps or hierarchical depth to find candidate hits. Test thickness and confidence, then blend toward local and global probes for invalid specular traces.

## Applicability and exceptions

Nearest depth cannot distinguish a thin board from a solid wall. Reusing camera color also approximates the outgoing direction.

## Checks

At linear front depth 5 a ray position at 5.5 lies behind a 0.1-thick plate but inside a 1-thick block. Pan the reflected object out of frame and inspect the fallback.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.5.8, 11.6.5 · pp. 496–497, 505–509 · Figs. 11.40–11.41

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
