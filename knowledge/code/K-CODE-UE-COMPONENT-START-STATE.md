---
id: K-CODE-UE-COMPONENT-START-STATE
title: Why an Unreal component that a constructor switched off still ticks or captures after spawn
summary: "A component's tick and activation at spawn come from bStartWithTickEnabled and bAutoActivate, not from a SetComponentTickEnabled call in the constructor; scene capture components additionally default to capturing every frame and on movement."
kind: reference
scope: Unreal Engine 5 actor components created as default subobjects, including USceneCaptureComponent2D; native C++ constructors and Blueprint defaults
keywords: [Unreal Engine, UActorComponent, component tick, PrimaryComponentTick, bStartWithTickEnabled, bCanEverTick, SetComponentTickEnabled, RegisterComponentTickFunctions, SetTickFunctionEnable, bAutoActivate, Activate, Deactivate, USceneCaptureComponent2D, bCaptureEveryFrame, bCaptureOnMovement, CaptureSceneDeferred, CaptureScene, scene capture, render target, on-demand capture, constructor, default subobject]
status: active
checked_at: "2026-12-08"
context:
  engine: Unreal Engine 5.8 source
---

## Guidance

**Tick at spawn.** When a component registers its tick function, the engine enables it with `SetTickFunctionEnable(bStartWithTickEnabled || IsTickFunctionEnabled())`. A constructor that calls `SetComponentTickEnabled(false)` while `PrimaryComponentTick.bStartWithTickEnabled` is still true is therefore undone at registration, and the component ticks every frame. To start with the tick off, set `PrimaryComponentTick.bStartWithTickEnabled = false` in the constructor (keep `bCanEverTick` true if code turns the tick on later). A runtime `SetComponentTickEnabled` after registration (for example in `BeginPlay`) does take effect.

**Activation.** `bAutoActivate` decides whether the component is active after registration. `UActorComponent::Deactivate` turns the tick off and clears the active flag only when the component is active; calling it on an inactive component does nothing.

**Scene capture defaults.** `USceneCaptureComponent` sets `bCaptureEveryFrame = true`, `bCaptureOnMovement = true` and `bAutoActivate = true`, and its tick can run. While active, `USceneCaptureComponent2D::TickComponent` queues `CaptureSceneDeferred()` every frame when `bCaptureEveryFrame` is on. With `bCaptureEveryFrame` off and `bCaptureOnMovement` on, every render transform update of the component (for example when it is attached to an animated bone) queues a capture. For a capture drawn only when code asks, set all three to false in the constructor and call `CaptureScene` (or `CaptureSceneDeferred`) explicitly. Read sibling capture classes together: a project often has one class that does this and others that silently rely on the defaults.

## Applicability and exceptions

- A Blueprint subclass or placed instance can override these defaults. A conclusion about runtime behavior needs the Blueprint or instance values as well as the C++ constructor.
- Base class constructors also write `PrimaryComponentTick`; read the whole constructor chain before deciding which value wins.
- Dedicated servers: `bAllowTickOnDedicatedServer = false` on scene capture components keeps their tick off on a dedicated server regardless of the start state.
- A test world that dispatches begin play differently (for example a transient automation world) may register ticks at a different time, so check the tick state after begin play, not after construction.

## Checks

- Search constructors for `SetComponentTickEnabled(false)` and check `bStartWithTickEnabled` in the same constructor chain; a constructor call with the start flag still true is dead code.
- For every scene capture owner, list `bCaptureEveryFrame`, `bCaptureOnMovement` and `bAutoActivate` (C++ and Blueprint) and the code that calls `CaptureScene`. A capture with no explicit caller and default flags renders every frame while active.
- A test that asserts "the component does not tick after begin play" catches the constructor mistake; asserting the constructor call alone does not.

## Evidence

UE 5.8 source inspection on 2026-12-08: `ActorComponent.cpp` lines 1742-1750 (tick registration uses `bStartWithTickEnabled || IsTickFunctionEnabled()`) and 2824-2833 (`Deactivate` acts only when `ShouldActivate()` is false); `SceneCaptureComponent.cpp` lines 168-176 and 645-653 (constructor defaults), 722-748 (`SendRenderTransform_Concurrent` captures on movement when not capturing every frame; `TickComponent` captures every frame). Task check the same day, read-only survey of a UE 5.8 game: three constructors called `SetComponentTickEnabled(false)` with the start flag still true, and an existing automation test there asserted that a fresh mesh ticks after begin play; of five capture classes, two set `bAutoActivate = false`, one set all three flags, and two relied on the defaults. Nothing was run or measured.
