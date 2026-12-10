---
id: K-CODE-UE-SKELETAL-LOD
title: How Unreal picks a skeletal mesh LOD, and why a mesh with its tick off keeps a stale LOD
summary: "The render thread computes a desired skeletal mesh LOD and the component tick applies it. Suspended ticks, bNoSkeletonUpdate and a leader mesh that is never in the scene each freeze the applied LOD; a global negative bias hides this and disables LOD-keyed settings. One measured removal of such a bias cut skinned triangles and animation worker time but not GPU time."
kind: reference
scope: Unreal Engine 5 skeletal mesh components (USkinnedMeshComponent, USkeletalMeshComponent), non-Nanite skeletal meshes
keywords: [Unreal Engine, skeletal mesh, LOD, level of detail, MinDesiredLODLevel, UpdateMinDesiredLODLevel, FSkeletalMeshObject, UpdateLODStatus, TickComponent, SetForcedLOD, ForcedLodModel, r.SkeletalMeshLODBias, LOD bias, r.SkeletalMeshLODRadiusScale, ScreenSize, LODHysteresis, ComputeBoundsScreenRadiusSquared, MaxDistanceFactor, EngineShowFlags.LOD, bThumbnailRendering, GetIsInFocus, FSceneView, FSceneViewFamily, view relevance, double buffering, one-frame latency, render thread, game thread, mutex, race condition, clamp, hysteresis, LOD popping, scalability, "FSkeletalMeshObject::UpdateMinDesiredLODLevel", "USkinnedMeshComponent::TickComponent", "USkinnedMeshComponent::SetForcedLOD", "SetComponentTickEnabled", bNoSkeletonUpdate, ShouldUpdateTransform, RefreshBoneTransforms, leader pose, SetLeaderPoseComponent, follower, MeshObject, PredictedLODLevel, ULODSyncComponent, device profile, DefaultDeviceProfiles.ini, LODToFrameSkipMap, AnimUpdateRateParams, update rate optimization, URO, r.SkeletalMeshForceLOD, ShowFlag.SkeletalMeshes, PrimitivesDrawn, skeletal share, class default override, measured saving]
status: active
checked_at: "2026-12-09"
context:
  engine: Unreal Engine 5.8 source
---

## Guidance

**Flow (who computes, who applies).**

1. **Render thread computes.** While the scene proxy gathers view relevance, `FSkeletalMeshObject::UpdateMinDesiredLODLevel` (`SkeletalRender.cpp`) runs once per view per frame.
   - It skips thumbnail views (`View->Family->bThumbnailRendering`) and view families that are not in focus (`GetIsInFocus()`; only editor viewports set this false, the default is focused).
   - It computes the screen radius squared of the bounds sphere (`ComputeBoundsScreenRadiusSquared`) and multiplies it by `LODScale` squared. `LODScale` is `r.SkeletalMeshLODRadiusScale` clamped to 0.25 to 1.0, so this cvar can only lower detail.
   - If `EngineShowFlags.LOD` is on, it walks LODs from worst to LOD1 and picks the first whose `(ScreenSize * 0.5)^2` exceeds the screen radius squared; LOD0 is the fallback. `ScreenSize` is a projected screen-size threshold.
   - Hysteresis: for LODs equal to or better than the current one, `LODHysteresis` is added to `ScreenSize`, so returning to a better LOD needs a larger on-screen size than leaving it. This prevents LOD popping at a boundary.
2. **Double buffering across views.** On the first call in a new frame number, the previous frame's working values are copied to the values the game thread reads (`MinDesiredLODLevel`, `MaxDistanceFactor`), and the working values restart. Later calls in the same frame (split screen, stereo) keep the minimum LOD and the maximum screen size. A mutex guards this only when the family has more than one view, because relevance runs in parallel.
3. **Game thread applies.** `USkinnedMeshComponent::TickComponent` calls `UpdateLODStatus` (`SkinnedMeshComponent.cpp`), which sets the LOD to `Clamp(MinDesiredLODLevel + LODBias, 0, MaxLOD)` unless a forced LOD is set. The result is one frame behind the render-thread computation.

**Pitfall.** If anything disables the mesh component tick (a custom sleep or idle optimization, `SetComponentTickEnabled(false)`), step 3 stops while step 1 keeps running for a visible mesh. The applied LOD freezes at its last value, so a frozen character seen far away stays at a coarse LOD when the camera approaches. A sufficiently negative global bias can mask stale selection at the cost of detail reduction for other meshes. `USkinnedMeshComponent::SetForcedLOD` takes a one-based selection (0 clears the override) and Epic documents application on the next tick. If a fixed LOD is appropriate, request it while ticks still run, observe it being applied, then suspend ticking. Clear it and verify automatic selection after resuming.

**Two more ways the applied LOD stays stale while the tick runs.**

- **`bNoSkeletonUpdate`.** `USkeletalMeshComponent::ShouldUpdateTransform` returns false while `bNoSkeletonUpdate` is set, so the bone refresh that carries a new LOD index to the render thread does not happen. The GPU skin path draws the LOD index of the last dynamic data it received. Turning the component tick back on is not enough; clear the flag (or refresh bones once) after `UpdateLODStatus` reports a change.
- **A leader that is never in the scene.** A leader pose mesh that is invisible, hidden in game and casts no shadow (cast shadow and hidden shadow both off) has no render state, so it has no `MeshObject`. `UpdateLODStatus_Internal` then reuses the old predicted LOD, and the leader pushes that LOD to every follower. Followers stay at that LOD even with no bias. Give the leader a LOD source: the engine's `ULODSyncComponent`, which reads the desired LOD of visible parts, or a driver that sets the leader's forced LOD from its visible followers.

**A global negative bias also switches off what depends on LOD.** `r.SkeletalMeshLODBias` is a scalability cvar; a value set in a device profile outranks the scalability groups, so low quality tiers lose their own bias too. With every mesh at LOD0, `r.SkeletalMeshLODRadiusScale`, update rate optimization frame skipping keyed by LOD (`LODToFrameSkipMap`, `AnimUpdateRateParams`) and per-node LOD thresholds in animation graphs have no effect. When such a line exists, read the commit that added it: it may record the frozen-LOD workaround above.

**Measuring what a bias change buys (console, no code change).**

- `r.SkeletalMeshLODBias` switches the bias at run time, so one session can alternate both values.
- `r.SkeletalMeshForceLOD N` forces LOD index N on every skinned component that still updates its LOD (-1 turns it off). Use it as a ceiling: it shows what the meshes that ignore the bias would add once they follow LOD. A frozen component (tick off, `bNoSkeletonUpdate`) keeps its old LOD even under this cvar, which identifies the frozen set.
- `ShowFlag.SkeletalMeshes 0` removes skinned meshes from the view. Drawn primitives with the flag on minus off is the skeletal share, the denominator for "how much of the skeletal cost did the bias remove".
- Read the applied LOD per component from the game (predicted LOD, forced LOD, leader, tick state, recently rendered) and group by mesh. A screenshot of `a.VisualizeLODs` is not a reliable record.
- Expect the saving to land where the work is done. Fewer skinned vertices lower GPU time only when vertex work is a visible part of the frame; LOD-keyed update rate skipping and bone reduction lower animation worker time first.

**Verify a "never in the scene" leader at run time.** A constructor that hides the leader mesh does not prove it is hidden in the running game: a subclass or Blueprint class default can make it visible again. Query the leader's visibility and predicted LOD in the game at two or three distances before designing a LOD source for followers.

## Applicability and exceptions

Applies to skeletal meshes rendered through `FSkeletalMeshObject`. Nanite skeletal meshes call the same function from their own proxy path, but their geometry detail is decided by Nanite, so verify separately. Scene captures do vote like normal views. Animation update rate optimization and visibility-based anim tick are separate systems: they can change pose update frequency without the component tick being off.

## Checks

- To see the effective LOD in game, use `a.VisualizeLODs 1` and temporarily set the bias cvar to 0.
- Search the project for `SetComponentTickEnabled(false)`, `PrimaryComponentTick.bCanEverTick`, and custom freeze or sleep states on actors with skeletal meshes; for each, check whether a forced LOD is set.
- Check each asset's LOD Settings (`ScreenSize`, `LODHysteresis`) before re-enabling LOD; once a global bias is removed, also check effective bias, minimum LOD, parent/leader synchronization and forced overrides.
- Measure GPU and CPU before and after; a LOD change is a hypothesis until a capture shows the saving.
- Search config for `r.SkeletalMeshLODBias` in device profiles and scalability files and read the history of any negative value.
- For each mesh that is frozen with `bNoSkeletonUpdate`, and for each hidden leader pose mesh, name what refreshes its LOD; with none, its LOD is fixed.
- Before acting on a source-traced LOD lock, dump the predicted LOD of the suspected components in a running game with the bias at 0 and again with `r.SkeletalMeshForceLOD 1`: components that change with the bias are not locked, components that change only when forced are near or have no lower LOD in use, components that never change are frozen.
- Check the per-LOD vertex counts of each asset. A mesh whose LODs have nearly the same vertex count gains nothing from LOD selection.
- Before removing a global negative bias, list which bias each scalability tier will then apply, and look at the local first-person character at the highest of them.

## Evidence

UE 5.8 source inspection on 2026-11-19 covered `SkeletalRender.cpp` (view filtering and accumulation), `SkinnedMeshComponent.cpp` (component update and clamp), `SceneView.h` and `EditorViewportClient.cpp` (focus). The stale selection was inferred from code. Neither the symptom nor the proposed ordering was tested in a running game, and no performance saving was measured. [Epic, FSkeletalMeshObject::UpdateMinDesiredLODLevel](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FSkeletalMeshObject/UpdateMinDesiredLODLevel?application_version=5.8) · [USkinnedMeshComponent](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/USkinnedMeshComponent?application_version=5.8) · [Set Forced LOD](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/Components/SkinnedMesh/SetForcedLOD?application_version=5.8)

UE 5.8 source inspection on 2026-12-08: `SkinnedMeshComponent.cpp` lines 4765-4776 (with no `MeshObject` the old predicted LOD is reused) and `SkeletalMeshComponent.cpp` lines 1876-1880 (`ShouldUpdateTransform` is false while `bNoSkeletonUpdate` is set). Task check the same day, read-only survey of a UE 5.8 game: a Windows device profile held `r.SkeletalMeshLODBias=-10`, and the commit that added it said LOD switching had stopped after invisible animation ticks were removed; the game's idle freeze set `bNoSkeletonUpdate` on visible meshes and its player leader mesh was invisible with both shadow flags off. Nothing was run or measured; the follower lock is traced from source, not observed.

Measured on 2026-12-09 in a UE 5.8 game (Development editor, play in editor with one client, 1478x667 viewport at 50% screen percentage, desktop CPU with a high-end GPU): a device profile bias of -10 against 0, alternated in 30 second windows in one session with 30 skinned monsters 4 to 19 m from the camera. Bias 0 put monsters at 5 m on LOD1 and from 8 m on LOD2 and removed 78% of the skeletal share of drawn primitives (2.22 million to 0.60 million). Animation worker time fell 45% (4.67 to 2.57 ms per frame, noise span 0.17), the game thread animation line fell 27%, and animations extracted per frame fell from 61 to 38; a third run on a quiet machine repeated both within 0.1 ms. The GPU time difference stayed inside noise (0.0 and -1.3 ms against a same-setting span near 2 ms), and the game thread total was 1.2 to 1.6 ms lower but inside twice its noise span, which an unrelated game thread line that jumped between 0.5 and 4 ms per window kept wide. A control run of a scene where no mesh changed LOD showed no difference on any line. In a real dungeon room only three monsters changed LOD and 60% of the rendered skinned vertices belonged to a prop mesh with a single LOD. A bias of 2, which the engine's default scalability gives the lowest view distance tier once the profile line is gone, put the local first-person character on LOD2, where the fists rendered as open flat hands. A second client's leader mesh and parts, which source inspection had expected to stay at LOD0, were visible in the running game and dropped to LOD1 at 6 m and LOD2 from 10 m. Three frozen prop meshes with three LODs stayed at LOD0 under `r.SkeletalMeshForceLOD 1`. One player body mesh had 1,707, 1,706 and 1,706 vertices on its three LODs. Editor play, not a packaged client; three runs reproduced the primitive counts.
