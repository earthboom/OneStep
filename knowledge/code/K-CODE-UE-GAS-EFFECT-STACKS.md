---
id: "K-CODE-UE-GAS-EFFECT-STACKS"
title: "Define effect refresh, stacking and expiration"
summary: "Separate an effect definition from its runtime specification. Decide what a second application changes in magnitude, count and remaining time."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["GameplayEffect","GameplayEffectSpec","stacking","Instant","Infinite","Has Duration","GAS","효과 중첩","만료","지속시간","재적용"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD"]}
---

# Define effect refresh, stacking and expiration

## Guidance

Separate an effect definition from its runtime specification. Decide what a second application changes in magnitude, count and remaining time.

GameplayEffect describes a rule. GameplayEffectSpec carries its runtime application data. Instant applies once. Has Duration stays active for a set interval. Infinite needs a removal condition. For repeated applications record how sources group, whether the cap rejects or replaces, how duration refreshes, and what expires together. Keep presentation derived from the active result.

## Applicability and exceptions

Independent timers and a shared refreshed timer can show identical totals immediately after reapplication. A cue count alone cannot distinguish them.

## Checks

Apply a ten-second effect at seconds zero and six. Sample at 9, 11 and 17. Repeat with a second source, a capped stack and explicit removal. Compare active entries, magnitude and remaining times.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Gameplay Effects - specs, duration and stacking](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-effects-for-the-gameplay-ability-system-in-unreal-engine)
- [Epic Ability System Component - Player State and Pawn](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-component-and-gameplay-attributes-in-unreal-engine)

See also [K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD](K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD.md).
