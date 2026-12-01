---
id: K-CODE-UE-LEVEL-PLACED-ACTOR-TEST
title: Reproduce a level-placed actor's startup in an Unreal automation test
summary: Spawn the placed class with SpawnActorDeferred, apply the values the level serializes and the attach parent
  before FinishSpawning, then assert a trace only the placement path leaves. Values set after FinishSpawning miss
  PreInitializeComponents and, in a world that has begun play, BeginPlay.
kind: method
scope: Unreal Engine 5.8 C++ automation and PIE tests that stand in for an actor a level places; recheck the spawn
  order for other engine versions
keywords: ["UWorld::SpawnActorDeferred","UGameplayStatics::FinishSpawningActor","AActor::FinishSpawning","AActor::PostActorConstruction","AActor::PreInitializeComponents","AActor::BeginPlay","DispatchBeginPlay","AttachToActor","FindFProperty","SetObjectPropertyValue_InContainer","level-placed actor","spawner","test fixture","attach parent","placement path","assertion discrimination","레벨 배치","지연 스폰"]
status: active
checked_at: '2026-11-27'
context:
  engine: "UE 5.8 source build, Win64 Editor, network PIE automation"
  verification: "One passing project test pair plus engine source reading; other engine versions and streamed levels unchecked"
---

## Guidance

A level-placed actor receives its instance values from serialization and its attach parent before its components initialize. A test that spawns the same class with `SpawnActor` and then sets values or attaches it is a different startup: in a world that has already begun play, `AActor::FinishSpawning` runs construction, `AActor::PostActorConstruction` (which calls `PreInitializeComponents` and component initialization) and `DispatchBeginPlay` before `SpawnActor` returns. Anything that reads the instance values or walks the attach chain during those calls sees the defaults instead.

To stand in for the placement:

1. Spawn the class the level places, not a runtime convenience subclass, with `UWorld::SpawnActorDeferred`.
2. Before finishing, apply only the values the level itself serializes on that instance. If such a value is a protected editable property with no setter, writing it by reflection (`FindFProperty` and `SetObjectPropertyValue_InContainer`) reproduces serialization. Do not use the same route to inject runtime state the real flow computes.
3. Attach the actor to the parent it sits under in the level (`AttachToActor`) before finishing.
4. Call `UGameplayStatics::FinishSpawningActor` (or `FinishSpawning`). Read results after it returns.
5. Assert the placement path by a trace only that path leaves, such as the spawned object's owner class equal to the placed class, or registration with the parent found through the attach chain. A check that compares the spawned data with the data source it came from stays true when the path is skipped.

## Applicability and exceptions

Read in UE 5.8 source: `FinishSpawning` executes construction, then `PostActorConstruction` calls `PreInitializeComponents`, and `DispatchBeginPlay` follows when the world has begun play. Actors loaded with a streamed level begin play through a different call (`DispatchBeginPlay(bFromLevelStreaming)`); this method does not reproduce level streaming order, construction-script reruns in the editor, or values that differ per cooked platform. If the world has not begun play, `BeginPlay` runs later with the world, so a test must wait for it.

## Checks

- Remove the attach step or the serialized value and confirm the test fails. If it still passes, its assertion does not observe the placement.
- Assert the owner or creator class against the class the level uses, read from the same configuration the game reads, not hard-coded.
- Destroy the stand-in parent and spawner with the spawned object when a test replaces it, so later steps do not see two placements.
- Set fixture bookkeeping (the current row or id) only after the spawn succeeds.

## Evidence

- Engine source, UE 5.8: `Runtime/Engine/Private/Actor.cpp` `AActor::FinishSpawning` (about line 4391, construction at 4432), `AActor::PostActorConstruction` (4447, `PreInitializeComponents` at 4457, `DispatchBeginPlay` at 4546); `Runtime/Engine/Classes/Engine/World.h` `SpawnActorDeferred` (3851); `Runtime/Engine/Classes/Kismet/GameplayStatics.h` `FinishSpawningActor` (71). Line numbers are from one local build and drift between releases.
- 2026-11-27 local project run: two network PIE automation cases placed a spawner class through this method under a linker parent. Both passed; the spawned object registered with the parent found through the spawner's attach chain, and its owner class matched the configured placed class. A review before the run found that the first version's check compared the spawned data with its own source row and would pass without the placement path; the owner-class assertion replaced it. The deliberate removal check in Checks was reasoned, not executed.
- [Epic, UWorld::SpawnActorDeferred](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UWorld/SpawnActorDeferred?application_version=5.8) · Related evidence class: [Self-consistent evidence can hide an incorrect native result](../../records/code/R-CODE-UE-EVIDENCE-PROXY.md)
