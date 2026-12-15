---
id: K-CODE-UE-CAMERA-LIMITS-ACROSS-POSSESSION
title: Reset controller-owned camera view limits on the owning client when the possessed pawn changes in Unreal
summary: APlayerCameraManager view limits (ViewYawMin/Max, ViewPitchMin/Max) belong to the player controller and survive a pawn change, while APawn::UnPossessed runs only on the authority. On a dedicated-server client, reset them where the client learns about the new pawn, in both AController::OnRep_Pawn and APlayerController::ClientRestart_Implementation.
kind: reference
scope: Unreal Engine 5 networked games where a pawn or its movement narrows the local player camera manager's view limits and the controller can later possess another pawn (death into a different pawn, vehicles, possession abilities)
keywords: [APlayerCameraManager, ViewYawMin, ViewYawMax, ViewPitchMin, ViewPitchMax, LimitViewYaw, LimitViewPitch, APawn::UnPossessed, AController::OnRep_Pawn, APlayerController::ClientRestart, ClientRestart_Implementation, ClientRetryClientRestart, OnPossessedPawnChanged, SetPawn, IsLocalPlayerController, dedicated server, possession, pawn change, camera clamp, aim clamp, view limit leak]
status: active
checked_at: "2026-12-11"
context:
  engine: Unreal Engine 5.8 source
---

## Guidance

- The view limits on `APlayerCameraManager` (`ViewYawMin`, `ViewYawMax`, `ViewPitchMin`, `ViewPitchMax`, `ViewRollMin`, `ViewRollMax`) are state of the controller's camera manager, not of the pawn. A pawn that narrows them for a state (wall running, a seat, a hiding spot) leaves them narrowed after the controller possesses another pawn unless someone writes the defaults back.
- A reset placed in the pawn's `UnPossessed` does not reach a remote client: `APawn::UnPossessed` runs on the authority, and on a dedicated server the controller there is not a local player controller, so a reset gated on the local controller returns early.
- On the owning client the old pawn also loses its controller. `AController::OnRep_Pawn` sets the old pawn's controller to null, so pawn-side cleanup that runs later (state end, tag removal callbacks) and is gated on "my controller is a local player controller" is skipped too.
- Reset on the controller where the owning client learns about the new pawn. There are two entry points, and either can arrive first:
  - `AController::OnRep_Pawn` (the replicated `Pawn` property, `REPNOTIFY_Always`), which also broadcasts `OnPossessedPawnChanged`.
  - `APlayerController::ClientRestart_Implementation`, which calls `SetPawn` directly and does not broadcast `OnPossessedPawnChanged`. `ClientRetryClientRestart_Implementation` ends in `ClientRestart`, so overriding `ClientRestart_Implementation` covers the retry too.
- Keep one function that writes the default limits and call it from the pawn-side reset and from both controller entry points. Write the fields directly. `LimitViewYaw`, `LimitViewPitch` and `LimitViewRoll` clamp the rotator passed to them, so calling them on a local copy of the control rotation and discarding it changes nothing.

## Applicability and exceptions

- Listen-server and standalone hosts already reset in `UnPossessed`, because their controller is local there. The client-side reset is harmless on them.
- Features that clamp the view must re-apply their clamp through the newly possessed pawn's local controller. A feature that expects a clamp to carry over a pawn change would break. Check every producer of the limits before adding the reset.
- Behavior change to weigh: when the controller re-possesses a pawn that still holds the clamping state (for example, returning from a temporary pawn to its own living pawn), that pawn starts unclamped until its state applies the clamp again. Per-tick producers recover on the next tick. Event-driven producers (a tag-added callback) recover only on the next state change.
- If a Blueprint camera manager subclass changes the default limits, writing engine-default constants may differ from that class's defaults. Read the class default object instead if the project relies on that.

## Checks

- Write a network PIE test with a dedicated server and an owning client. Narrow the limits through the real producing state, possess another pawn on the server, and observe the client camera manager's limits over an observation window once the client controller locally controls the new pawn.
- Make the test discriminating. Assert as a precondition that the client limits were actually narrowed before the possession. Check that the test fails on the code without the controller-side reset.
- Run both a zero-latency and a high-latency variant, because `ClientRestart` and the `Pawn` replication can arrive in either order.

## Evidence

Read in the UE 5.8 source on 2026-12-11, `Engine/Source/Runtime/Engine/Private`:

- `Controller.cpp`: `OnRep_Pawn` sets the old pawn's controller to null (around lines 555 to 558) and broadcasts `OnPossessedPawnChanged` only there and in `Possess` and `UnPossess` (around lines 350, 404, 572). `SetPawn` (around line 530) broadcasts nothing.
- `PlayerController.cpp`: `ClientRetryClientRestart_Implementation` calls `SetPawn` and then `ClientRestart` (around lines 797 to 813).

Runtime, one studio project, 2026-12-11: a wall-run state narrowed yaw to plus or minus 90 degrees and pitch to plus or minus 45 degrees. The reset lived only in the pawn's `UnPossessed`. A network PIE test with a dedicated server and two clients possessed another pawn on the server while the client was wall running. Before the fix, the client limits stayed at the narrowed values in the baseline and 150 ms lag variants. After adding the reset to `OnRep_Pawn` and `ClientRestart_Implementation`, both variants passed. Not tested: the real death path, listen-server hosts, and Blueprint camera manager subclasses with custom defaults.
