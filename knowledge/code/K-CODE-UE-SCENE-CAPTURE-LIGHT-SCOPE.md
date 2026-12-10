---
id: K-CODE-UE-SCENE-CAPTURE-LIGHT-SCOPE
title: How to keep a light that belongs to one Unreal scene capture out of other captures that share its lighting channel
summary: A show-only list filters primitives, not lights, so a light placed for one capture also lights the subjects of every other capture in range on the same lighting channel. For a capture drawn by an explicit CaptureScene call, show the light right before the call and hide it right after; the call pushes pending render state before it renders, so the light is in exactly that draw.
kind: method
scope: Unreal Engine 5 USceneCaptureComponent2D or USceneCaptureComponentCube drawn on demand with CaptureScene on the game thread, with local lights that exist only for that capture; direct lighting
keywords: [USceneCaptureComponent2D, USceneCaptureComponentCube, CaptureScene, CaptureSceneDeferred, SendAllEndOfFrameUpdates, ShowOnlyActors, ShowOnlyComponents, PRM_UseShowOnlyList, ESceneCapturePrimitiveRenderMode, ULocalLightComponent, SetVisibility, lighting channel, bCaptureEveryFrame, scene capture, portrait capture, preview studio, light leak, light isolation]
status: active
checked_at: "2026-12-07"
context:
  engine: Unreal Engine 5.8 source
---

## Guidance

**Why the leak happens.** `PRM_UseShowOnlyList` with `ShowOnlyActors` or `ShowOnlyComponents` decides which primitives a capture draws. It does not decide which lights affect those primitives. Lights are chosen by the scene as usual: range, visibility and lighting channel. When several capture rigs stand near each other and use the same lighting channel, each rig's light also reaches the other rigs' subjects, and each capture comes out brighter or tinted depending on which neighbours happen to be active.

**Scope a light to one draw.** When the capture is drawn by an explicit `CaptureScene` call, keep the rig's lights hidden and wrap the call:

1. `SetVisibility(true)` on the rig's lights.
2. `CaptureScene()`.
3. `SetVisibility(false)` on the same lights.

`CaptureScene` calls `UWorld::SendAllEndOfFrameUpdates` before it builds and executes the render, so the visibility change made in step 1 reaches the scene before this draw. The change in step 3 is pushed before whatever renders next: the next explicit capture pushes pending state itself, and the main view renders after the frame's end-of-frame update. Two rigs that capture in the same frame therefore do not see each other's lights.

Hide the lights once at startup as well, so the state before the first capture is the same as the state between captures.

**Collect the lights by structure, not by name.** Treat "lights attached directly under the capture component" (or another explicit attachment rule) as the set to toggle, and reuse the same list for any other per-capture light adjustment. State the rule where content authors read it: a light attached elsewhere is never hidden and will leak.

## Applicability and exceptions

- Holds for `CaptureScene`. `CaptureSceneDeferred` and `bCaptureEveryFrame` draw later in the frame, after the code that would hide the light again, so this wrapping does not scope a light for them. Use separate lighting channels or distance for those.
- Checked for direct lighting from local lights. Effects that accumulate over frames (temporal history, cached or virtual shadow maps, Lumen indirect lighting and reflections) may respond differently to a light that exists for one draw. Compare the picture against the always-on result by eye before relying on it.
- Lighting channels give only a few independent groups. They isolate a small fixed number of rigs but do not scale to a pool of rigs of unknown size, which is where per-draw visibility is the better tool.
- Toggling visibility re-creates the light's render state on each capture. That is acceptable for an occasional on-demand capture and wrong for a capture that draws every frame.
- A capture that is not visible, or is culled by detail mode, returns from `CaptureScene` without pushing state or rendering. The lights are still hidden again by step 3, so no state is left behind.

## Checks

- With two rigs close together, capture one while the other has a subject waiting. The waiting subject and the captured picture must not change brightness with the neighbour's state.
- Automate the direction of the effect rather than a fixed value: draw the rig's render target once while its lights are expected to be hidden and once through the normal capture path, read the mean pixel brightness of both, and require the normal picture to be clearly brighter. Keep the threshold loose, since most of a portrait is background.
- After any capture, assert that every light in the toggled set reports not visible.
- If the picture looks darker than the always-on version, suspect an accumulated effect listed above before changing light intensity.

## Evidence

- Unreal Engine 5.8 source, `Engine/Source/Runtime/Engine/Private/Components/SceneCaptureComponent.cpp`: `USceneCaptureComponent2D::CaptureScene` and `USceneCaptureComponentCube::CaptureScene` both call `World->SendAllEndOfFrameUpdates()` and then create and execute the scene render builder; `CaptureSceneDeferred` only queues the component. Read on 2026-12-07.
- Same engine, `Engine/Source/Runtime/Engine/Classes/Components/SceneCaptureComponent.h`: `ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList` is documented as rendering only the primitives in the show-only list.
- Tested on 2026-12-07 in one project on that engine with an on-demand portrait capture rig: a draw made while the rig's lights were hidden read a mean brightness of 0.49, and the rig's own wrapped capture read 6.41, in a networked play-in-editor automation run. This shows the wrapped light is present in its own draw and absent outside it. Neighbour isolation with two rigs active and the visual match against always-on lights were not measured in that run.
