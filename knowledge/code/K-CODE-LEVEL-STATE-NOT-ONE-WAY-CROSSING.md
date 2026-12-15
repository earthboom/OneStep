---
id: K-CODE-LEVEL-STATE-NOT-ONE-WAY-CROSSING
title: Drive a threshold-dependent presentation on a replica from a level state, not from a one-way crossing seen in the per-frame update
summary: When a replicated value can jump across a threshold (a late or corrected state arrives), a presentation switched only when the per-frame update sees the value cross upward stays wrong after a jump back down or a decision made at activation; keep one cached boolean state on the value's owner, recompute it in both the per-frame update and the replication apply path, and broadcast every change in both directions.
kind: lesson
scope: Networked games where a client replica derives a value (progress, charge, fill) from replicated state and a client-side presentation (animation, sound, UI) depends on whether the value is past a threshold; Unreal Engine 5 checked, the mechanism is engine independent
keywords: [edge-triggered, level-triggered, threshold crossing, late replication, replica, RepNotify, ReplicatedUsing, OnRep, state apply, per-frame update, Tick, montage switch, UAbilitySystemComponent::OnRep_ReplicatedAnimMontage, IsLocallyControlled, autonomous proxy, presentation state, 경계 넘김, 상태 값, 늦은 복제]
status: active
checked_at: "2026-12-14"
context:
  engine: Unreal Engine 5.8 (release/5.8.0p5 source)
---

## Guidance

A crossing detector (`if (!Was && Now) Switch();` in `Tick`) answers "did the value just cross upward in a frame I simulated". On a replica the value can also change without a simulated frame: a replicated schedule arrives late, a correction moves it back, or an ability activates in the same frame the state lands. A one-way detector then leaves the presentation out of step until the next crossing, which may never come.

Use a level state instead:

1. The actor that owns the value keeps one cached boolean (for example `bAtFull`) and one predicate function that defines the threshold. Every threshold test in that actor calls the predicate, so the boundary has one definition.
2. A refresh function recomputes the boolean from the current value and broadcasts a "changed" event only when it differs from the cached one, in either direction.
3. Call the refresh from the per-frame update and from the replication apply path (the RepNotify handler, `ReplicatedUsing=` in Unreal, or whatever applies a received snapshot). Call it before any generic "state applied" broadcast, so listeners that adjust the presentation (for example a play rate) act on the already switched presentation.
4. The public getter returns the cached boolean, not a fresh computation. A consumer that decides at activation and the change event then see the same value, so there is no window where the getter says "past" but the event has not fired yet.
5. A consumer switches only presentations it owns. If something else is playing (a hit reaction, a stun), it ignores the change instead of overriding it.

In Unreal Gameplay Abilities this matters for the owning client in particular: `UAbilitySystemComponent::OnRep_ReplicatedAnimMontage` applies the replicated montage only when `!AbilityActorInfo->IsLocallyControlled()`, so the owning client must switch its own montage from its own state, while other clients follow the server's montage.

## Applicability and exceptions

- Checked on one Unreal 5.8 project: a held interaction whose looping animation must change when a replicated progress reaches its end. The mechanism (missed jumps of an edge detector) is general; other engines and value types were not tested.
- A purely one-shot effect that must play once at the moment of crossing (a sound sting, a link message to other actors) is an event, not a level. Keep the server-side crossing detection for it; the two judgments can share the predicate but not the trigger.
- If the replicated state has no apply hook on the client (the value is computed only from time), the per-frame refresh alone is enough as long as the change event fires both ways.
- Switching back from the end state may restart the presentation from its beginning (an intro section, a start sound). Decide whether to start at the loop section; taking the section name from data avoids hard-coding it.

## Checks

- List every place that decides from the threshold (activation, per-frame update, replication apply, server boundary events). Each must use the same predicate, and each client-side decision must read the cached state.
- For each consumer of the change event, write what it does in both directions and what it does when an unrelated presentation is playing.
- In an automated network test, make the client replica receive an injected state across the threshold in both directions through its real RepNotify path, assert the presentation follows each time, then re-apply the server's state so later steps do not run on a diverged replica.
- Disable the downward broadcast once and confirm the test fails; then restore it.

## Evidence

- Engine source, Unreal Engine 5.8 (release/5.8.0p5): `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Private/AbilitySystemComponent_Abilities.cpp`, `UAbilitySystemComponent::OnRep_ReplicatedAnimMontage` (line 3279), with the montage application inside `if (!AbilityActorInfo->IsLocallyControlled())` at line 3303. `Engine/Source/Runtime/CoreUObject/Public/UObject/ObjectMacros.h` line 1130 documents `ReplicatedUsing=FunctionName` as notifying when a property is replicated.
- Local controlled demonstration, 2026-12-14, one project automation suite (project details stay in the originating project): a code reviewer found that a late replicated schedule crossing the end left the owning client's animation wrong. After moving to the level state above, a network test injected a below-end schedule and then an end schedule into the owning client's replica and restored the server schedule; with the downward broadcast blocked the injected step failed ("not playing" the push animation), and with the fix all 49 related tests passed in one environment.
- Not tested: a jump in the same frame as activation (frame-internal ordering), other engines, and non-animation presentations.
