---
id: "K-CODE-UE-GAS-OWNER-AVATAR"
title: "Choose the ASC lifetime across respawn and possession"
summary: "Choose the Ability System Component host by what survives a body change. Rebuild actor information when the acting body changes."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["UAbilitySystemComponent::InitAbilityActorInfo","OwnerActor","AvatarActor","PlayerState","ASC","GAS","리스폰","아바타 교체","능력 초기화"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-FRAMEWORK-STATE-SCOPE"]}
---

# Choose the ASC lifetime across respawn and possession

## Guidance

Choose the Ability System Component host by what survives a body change. Rebuild actor information when the acting body changes.

UAbilitySystemComponent::InitAbilityActorInfo pairs the logical OwnerActor with the physical AvatarActor. They may coincide on a Pawn. An ASC on PlayerState can outlive a replacement Pawn. Classify grants, attributes, effects and input bindings individually as persistent or per-avatar. For each role wait for the correct owner and avatar, detach old listeners, initialize the pair and publish readiness once per pairing.

## Applicability and exceptions

Persistent hosting alone does not decide which effects carry over. A Controller change may require refreshing input even with the same avatar. Verify the receiving project's initialization hooks.

## Checks

Possess A, replace it with B and deliver a late A callback. Assert the current actor pair on server and client, a single input reaction, correct grant count and intended effect carryover.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic UAbilitySystemComponent - InitAbilityActorInfo](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/UAbilitySystemComponent/InitAbilityActorInfo)
- [Epic Ability System Component - Player State and Pawn](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-component-and-gameplay-attributes-in-unreal-engine)

See also [K-CODE-UE-FRAMEWORK-STATE-SCOPE](K-CODE-UE-FRAMEWORK-STATE-SCOPE.md).
