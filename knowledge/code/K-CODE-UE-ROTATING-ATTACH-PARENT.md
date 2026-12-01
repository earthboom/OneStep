---
id: K-CODE-UE-ROTATING-ATTACH-PARENT
title: What to check when a part that animated through bones starts rotating as a whole component in Unreal
summary: "When a spinning part changes from a bone-animated skeletal mesh to a component whose relative rotation code drives, everything attached to that component (effects, sounds, child components) now spins with it. List the attach consumers and move those that must not turn to a parent that only translates."
kind: method
scope: Unreal Engine 5 scene component attachment; effects spawned attached to a component (UNiagaraFunctionLibrary::SpawnSystemAttached, gameplay cue attach targets)
keywords: [Unreal Engine, USceneComponent, AttachToComponent, attach parent, relative rotation, SetRelativeRotation, SpawnSystemAttached, EAttachLocation, KeepRelativeOffset, FGameplayCueParameters, TargetAttachComponent, skeletal mesh, static mesh, bone animation, procedural rotation, art swap, consumer audit]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8
---

## Guidance

A child attached to a `USceneComponent` takes its world transform from the parent's world transform combined with its own relative transform. A bone animation inside a skeletal mesh moves only the bones; the component transform stays put, so things attached to the component (not to a bone socket) did not turn. When the same visual is rebuilt as a static mesh whose `SetRelativeRotation` is driven from code, the component itself turns, and every child attached to it turns too.

Before replacing a bone-animated part with component rotation:

1. List the attach consumers of that component: child components in the actor, effect spawns that pass it as the attach target (`SpawnSystemAttached`, a gameplay cue's `TargetAttachComponent`), and sound components attached to it.
2. For each, decide whether it must follow the spin. Sparks at a contact point, warning effects and sounds usually must not.
3. Attach those to a parent that carries the translation but not the rotation (the component that moves the part), or spawn them at a world location.
4. With `EAttachLocation::KeepRelativeOffset` and no offset, the effect sits at the new parent's pivot with the new parent's orientation. If the old parent had a rest rotation, the effect's orientation changes; check it on screen.

Also keep the rotation off the component that defines gameplay geometry (sweep origin, collision). Rotate a dedicated visual child instead.

## Applicability and exceptions

This applies to attachment through the component, not to bone sockets: an effect attached to a socket on a bone already followed the bone animation, and keeps following the new rotation only if the socket moves the same way. A consumer that is meant to roll with the part (a decal or mesh glued to the rim) should stay on the rotating component.

## Checks

- Search the actor's graphs and the spawning code for every use of the rotating component as an attach target; count them before and after the change.
- An automated check can assert the attach target identity of each spawned effect; the look still needs a visual check.

## Evidence

Applied on 2026-11-30 in a game trap whose gear changed from a skeletal mesh with an animation blueprint to a static mesh rotated by travel distance; a review found that two gameplay cues attached to the gear component would now spin. The cues were moved to the translating parent and an automation test asserts the new attach target. The on-screen look before and after was not observed. Engine behavior: in UE 5.8 an attached spawn through `FFXSystemSpawnParameters` with `KeepRelativeOffset` and a zero location places the system at the attach parent's pivot (source inspection of the project's cue spawn path, not separately tested). [Epic, USceneComponent::AttachToComponent](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/Components/USceneComponent/AttachToComponent?application_version=5.8) · [Epic, Actor and component transforms](https://dev.epicgames.com/documentation/unreal-engine/transforming-actors-in-unreal-engine?application_version=5.8)
