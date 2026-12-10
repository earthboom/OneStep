---
id: K-CODE-UE-NIAGARA-POOL-RELEASE
title: How to return a pooled Niagara component so it does not stay attached until the world ends
summary: "A Niagara component spawned with ENCPoolMethod::ManualRelease returns to the pool only through ReleaseToPool; Deactivate alone leaves it registered and attached. Frequent one-shot effects can use AutoRelease instead of ENCPoolMethod::None."
kind: reference
scope: Unreal Engine 5 Niagara components spawned through UNiagaraFunctionLibrary or FFXSystemSpawnParameters with world component pooling enabled
keywords: [Unreal Engine, Niagara, UNiagaraComponent, UNiagaraComponentPool, ENCPoolMethod, ManualRelease, ManualRelease_OnComplete, AutoRelease, None, ReleaseToPool, Deactivate, DeactivateImmediate, OnSystemComplete, ReclaimWorldParticleSystem, SpawnSystemAtLocation, SpawnSystemAttached, SpawnSystemAttachedWithParams, FFXSystemSpawnParameters, FX.NiagaraComponentPool.Enable, MaxPoolSize, object pooling, component leak, user parameter]
status: active
checked_at: "2026-12-08"
context:
  engine: Unreal Engine 5.8 source
---

## Guidance

**Pool methods (meaning).** `None` creates a new component per spawn and, with auto destroy, destroys it on completion. `AutoRelease` returns the component to the world pool when the system completes. `ManualRelease` keeps the component for the caller until the caller calls `ReleaseToPool()`. `ManualRelease_OnComplete` is the state `ReleaseToPool()` sets on a still-active component: it deactivates and returns to the pool when the system completes.

**The leak.** A pooled component is created with auto destroy off. When a `ManualRelease` system completes without `ReleaseToPool()`, `OnSystemComplete` only destroys its render state: the component stays registered and attached to its parent until the world is torn down, and the pool never gets it back, so the next spawn creates another one. Release path for a `ManualRelease` component: call `Deactivate()` (for a fade out) and then `ReleaseToPool()`, or just `ReleaseToPool()`, which deactivates an active component and defers the return until completion. When a project has several cue or effect classes that keep `ManualRelease` arrays, give them one release helper; a copied cleanup that calls only `Deactivate()` is the usual divergence.

**Frequent one-shot effects.** Impact, hit and explosion effects spawned at a location with `None` (the default argument of `SpawnSystemAtLocation`) create and register a component per hit. `AutoRelease` reuses components. The pool resets transform state on reclaim but the caller should set every user parameter on each spawn, because a reused component can still hold the previous values. Each system keeps up to its `MaxPoolSize` idle components resident, which trades memory for spawn cost.

## Applicability and exceptions

- Pooling is on when `FX.NiagaraComponentPool.Enable` is 1 (the engine default); with it off, every component has pool method `None` and `ReleaseToPool()` only logs a warning.
- Pooled components are owned by the world settings, not by the spawning actor. An attached pooled effect whose lifetime must follow its attach parent needs review before switching from `None` to a pooled method.
- Spawn cost savings are not measured here; measure spawn frequency and game-thread time before claiming a payoff.

## Checks

- For each `ManualRelease` spawn site, find the release path and confirm it calls `ReleaseToPool()`.
- A regression test can spawn, run the cleanup twice and assert the previous components are back in the pool or no longer attached.
- For a frequent effect switched to `AutoRelease`, list every user parameter it reads and confirm each is set per spawn.

## Evidence

UE 5.8 source inspection on 2026-12-08, `Engine/Plugins/FX/Niagara/Source/Niagara/Private`: `NiagaraComponent.cpp` lines 816-856 (`ReleaseToPool`: inactive components are reclaimed at once, active ones switch to `ManualRelease_OnComplete` and deactivate) and 1866-1893 (`OnSystemComplete`: only `AutoRelease` and `ManualRelease_OnComplete` are reclaimed; otherwise auto destroy or only render state destruction); `NiagaraComponentPool.cpp` lines 110-116 (pooled components are created with auto destroy off and outer set to the world settings) and around line 136 (reclaim resets relative scale); no reset of user parameter overrides was found in the reclaim path read. Task check the same day, read-only survey of a UE 5.8 game: one cue class spawned with `ManualRelease` and cleaned up with `Deactivate()` only, while its base class and two sibling cues also called `ReleaseToPool()`; four frequent impact effects spawned with `None`. Nothing was run or measured.
