---
id: K-CODE-RTR-OBSCURANCE
title: "Why does ambient occlusion turn a room black?"
summary: "Infinite rays eventually hit the walls in a closed room, even when those walls return light."
kind: reference
scope: "Opaque diffuse surfaces and approximate local occlusion"
keywords: ["ambient obscurance","AO radius","multi bounce AO","distance field AO","거리 기반 차폐","AO 반경","다중 반사 AO","거리장 AO"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-AMBIENT-OCCLUSION]
---

# Why does ambient occlusion turn a room black?

## Guidance

Limit the influence by distance for local creases. Use local albedo to estimate interreflection only where nearby surfaces have similar colors.

## Applicability and exceptions

A local correction cannot infer the color of a contrasting wall. Apply occlusion only to eligible light contributions.

## Checks

With kA 0.5 and diffuse albedo 0.8, the local geometric-series model returns about 0.8333.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§11.3.2–11.3.5 · pp. 448–457 · Figs. 11.9–11.13 · Eqs. 11.11–11.13

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). The example is a simplified CPU model. No GPU measurements were made.
