---
id: K-GAME-AREA-EFFECT-HANDOFF
title: "How can overlapping auras keep one active provider per target?"
summary: "Track eligible providers and the applied effect per recipient and effect channel. On loss of the active provider, remove its effect and try the remaining eligible providers."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["aura","area effect","overlap","handoff","channel","오라","범위 효과","인계"]
kind: method
status: active
checked_at: '2026-12-01'
---

# How can overlapping auras keep one active provider per target?

## Guidance

Track eligible providers and the applied effect per recipient and effect channel. On loss of the active provider, remove its effect and try the remaining eligible providers.

## Applicability and exceptions

Choose whether the first eligible source remains active, the strongest source takes over, or multiple effects may stack. An unsuccessful application must not occupy the active slot.

## Checks

Enter A, B and C, remove A, then re-enter A. Read active count, source and strength at each step. Add a rejected first application and an independent channel.

## Evidence

A channelled music ability's saved trigger and native area task were traced to an ordered source handoff. Runtime scenarios were read in source. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
