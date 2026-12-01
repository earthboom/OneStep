---
id: K-CODE-UE-GAS-HIT-OUTCOME
title: Verify combat feedback and the authoritative hit outcome
summary: Track one accepted or rejected hit through ability activation, target data, effect application and the target attribute. Count owner and observer feedback independently.
kind: method
scope: Multiplayer Unreal GAS combat with separate simulation and audiovisual feedback
keywords: [Gameplay Ability System, GameplayEffect, GameplayCue, Attribute Set, combat hit feedback, authoritative damage, 타격 연출, 피해 판정]
status: active
checked_at: '2026-12-01'
---

# Verify combat feedback and the authoritative hit outcome

## Guidance

A Gameplay Ability coordinates an action. A GameplayEffect can change attributes in an Attribute Set. A GameplayCue provides audiovisual feedback. Identify which machine executes the ability, which result the server accepts, and which presentation can play immediately on the owner. Read the target's resulting attribute or effect, including absorption or immunity when relevant.

## Applicability and exceptions

Individual abilities select their execution policy. Some effects change state without health loss. A locally hosted session can execute authority and presentation paths in the same process.

## Checks

For an accepted hit observe effect applications, resulting attributes, and owner/victim feedback separately. Repeat with a rejected hit, a block and cancellation before contact. Under delayed replication verify convergence after delivery. Compare a standalone host separately when supported.

## Evidence

Epic documents the responsibilities of abilities, attributes, effects and cues. The proposed observations test a consuming game's contracts. No network or gameplay fixture was executed for this reference. [Gameplay Ability System](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-the-unreal-engine-gameplay-ability-system)