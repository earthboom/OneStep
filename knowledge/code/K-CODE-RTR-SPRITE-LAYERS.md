---
id: K-CODE-RTR-SPRITE-LAYERS
title: "Why can two sprite layers have no correct global draw order?"
summary: "Different parts of an overlapping pair can require opposite depth orders."
kind: reference
scope: "Layered screen images and depth-positioned sprites"
keywords: ["sprite layers","layered sprites","painter ordering","sprite parallax","스프라이트 레이어","그림 순서 알고리즘","레이어 깊이 교차","스프라이트 시차"]
status: active
checked_at: "2026-12-12"
---

# Why can two sprite layers have no correct global draw order?

## Guidance

Composite back to front where one depth describes each layer. Use per-pixel depth or a richer representation if surfaces interleave.

## Applicability and exceptions

Alpha retains coverage but does not say which layer is nearer. A small warp cannot supply surfaces hidden at capture.

## Checks

Place one end of a sprite ahead of another layer and its other end behind, then inspect both overlaps.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §13.5 · pp. 550–551 · Fig. 13.3
