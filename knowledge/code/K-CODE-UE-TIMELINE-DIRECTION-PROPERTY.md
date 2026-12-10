---
id: K-CODE-UE-TIMELINE-DIRECTION-PROPERTY
title: Why a native FTimeline's direction property stays Forward and how to read the play direction reliably
summary: FTimeline writes the member named by SetDirectionPropertyName only when a property set object was given through SetPropertySetObject; without it the member keeps its zero value (Forward), so a finished handler that branches on Backward never runs. Ask the timeline with IsReversing instead, or keep the property set object.
kind: reference
scope: Unreal Engine 5 native code that owns an FTimeline (or drives a UTimelineComponent from C++) and reads the play direction in an update or finished callback
keywords: [FTimeline, UTimelineComponent, SetDirectionPropertyName, SetPropertySetObject, ETimelineDirection, Forward, Backward, IsReversing, SetPlaybackPosition, SetTimelineFinishedFunc, AddInterpFloat, PropertyName, reverse finished, cleanup never runs]
status: active
checked_at: "2026-12-09"
context:
  engine: Unreal Engine 5.8 source
---

## Guidance

`FTimeline` has two optional reflection features that share one switch:

- `AddInterpFloat(Curve, Func, PropertyName, TrackName)` (and the vector and colour variants) can write the track value into a property of an object.
- `SetDirectionPropertyName(Name)` can write the current `ETimelineDirection` into a byte or enum property of an object.

Both write only when `SetPropertySetObject(Object)` supplied the object. In `FTimeline::SetPlaybackPosition` the direction block is `if (DirectionPropertyName != NAME_None) { if (PropSetObject) { ... } }`. With no property set object nothing is written and nothing is logged.

Consequences for native code that keeps a `TEnumAsByte<ETimelineDirection::Type>` member and passes it to callbacks:

- The member keeps its initial value. A `UObject` member is zero-initialised, and `Forward` is the first enumerator, so every callback reports `Forward`, including the finished callback of a reverse play.
- Logic such as "when the reverse play finishes, release the resource" compares against `Backward` and silently never runs. Playback itself looks correct because the float callback still fires.

Reliable ways to know the direction:

- Call `FTimeline::IsReversing()` (or `UTimelineComponent::IsReversing()`) inside the callback. It reads the timeline's own state and needs no reflection.
- Or keep `SetPropertySetObject(this)` together with `SetDirectionPropertyName`, and make sure the named property is a reflected `UPROPERTY` of that object.

## Applicability and exceptions

- A Blueprint timeline node is not affected: the Blueprint compiler wires the property set object and the direction variable.
- With a property set object, each track that carries a non-`None` property name must name a real float (or vector, colour) property of that object; otherwise the engine logs `SetPlaybackPosition: No float property '<name>' in '<object>'` on first use. Removing the property set object silences that message and also disables the direction write. To silence only the message, pass `NAME_None` as the track's property name instead.
- The direction property is written during `SetPlaybackPosition`, so it reflects the direction of the most recent tick. `IsReversing()` reflects the last `Play` or `Reverse` call.
- Whether resources that such a handler was meant to release (for example a camera post process blendable) carry a real cost when left registered is a separate question that needs measurement.

## Checks

- Search the owning class for `SetDirectionPropertyName`. If `SetPropertySetObject` is not called on the same timeline, treat every direction value read from the member as `Forward`.
- For each finished or update handler that branches on `ETimelineDirection::Backward`, list what the branch releases or resets, and test that the release happens after a reverse play runs to its end. Assert the released state itself, not only that playback values moved.
- When reviewing a change that removes `SetPropertySetObject`, list the direction readers before accepting it.

## Evidence

- UE 5.8 source, read on 2026-12-09: `Engine/Source/Runtime/Engine/Private/Timeline.cpp`, `FTimeline::SetPlaybackPosition` (property set object fetched once; float track property write and its `No float property` log inside `if (PropSetObject)`; direction write inside `if (DirectionPropertyName != NAME_None)` then `if (PropSetObject)`), `FTimeline::SetPropertySetObject`, `FTimeline::SetDirectionPropertyName`. `Engine/Source/Runtime/Engine/Classes/Components/TimelineComponent.h`: `ETimelineDirection::Type` declares `Forward` first; `SetPropertySetObject` is documented as optional; `IsReversing` is public on both `FTimeline` and `UTimelineComponent`.
- One studio project, automation test run on 2026-12-09 in a network PIE client world: a native object owning an `FTimeline` called `SetDirectionPropertyName` without `SetPropertySetObject`; after a reverse play of a 0.3 second curve the cleanup guarded by `Backward` had still not run when the step's wait of about one minute expired, while a second test confirmed the reverse play did drive the curve value. The project history shows the `SetPropertySetObject` call was removed in a change that silenced a timeline message. That the member value was `Forward` at the callback was derived from the source, not observed directly.
