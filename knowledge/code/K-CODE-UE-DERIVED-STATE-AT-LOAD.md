---
id: K-CODE-UE-DERIVED-STATE-AT-LOAD
title: Before moving a repeated derivation on a loaded UObject to load time, where must the derived members be initialized?
summary: Members that are not UPROPERTY are not serialized, and a loaded UObject starts with them zero-filled, so an editor import step that set them does not survive a save and reload. A derivation that runs on every use can be the only runtime initializer; moving it to load time needs PostLoad for loaded objects, a separate call for newly created objects (PostLoad does not run for them), and an editor change hook if the source property can be edited.
kind: method
scope: Unreal Engine 5 UObject classes, such as data assets and behavior tree nodes, that cache values derived from serialized properties in non-reflected members
keywords: [PostLoad, UObject::PostLoad, StaticAllocateObject, FMemory::Memzero, zero-initialized UObject memory, UPROPERTY, non-serialized member, transient member, derived state, cached classification, idempotent derivation, PostEditChangeProperty, PostEditUndo, PostDuplicate, NewObject, data asset, load-bearing call, 로드 시 계산, 파생 상태, 직렬화되지 않는 멤버]
status: active
checked_at: "2026-12-04"
context:
  engine: Unreal Engine 5.8
---

## Guidance

A class can keep values derived from its serialized properties in plain C++ members, for example an enum classification computed by a `switch` on a serialized type field. If the derivation is called at every use, it looks redundant: the result depends only on the source property, so calling it again gives the same value. Before moving it to load time, find every path that fills the members, because the repeated call may be the only one that runs in a shipped game.

- **Non-reflected members are not saved.** Only `UPROPERTY` members are serialized. A value an editor import function writes into a plain member is gone after the asset is saved and loaded again.
- **A loaded object starts zero-filled.** UObject allocation clears the object's memory before construction, so a plain member without a default initializer holds zero after load. For an enum that is usually the `None` value, so readers silently treat every object as unclassified instead of crashing.
- **`UObject::PostLoad` runs after an object is loaded, not when it is created.** Override it to compute the derived members once for loaded objects, and call `Super::PostLoad()` first.
- **Other entry points need their own call.** An object made with `NewObject` (runtime, tests) never gets `PostLoad`. An object whose source property is edited in the editor keeps the old derived value until it reloads, unless `PostEditChangeProperty` (and `PostEditUndo`) recompute it. A duplicated object may need `PostDuplicate`.

Where the derivation is cheap and has no other state, a getter that computes the value from the source property on each call removes the cached members and every initialization path at once. Weigh that against the size of the rewrite and the project's style rules for the code being rewritten.

## Applicability and exceptions

- The move is behavior preserving only if the source property never changes at runtime. Search for runtime writers of the property before relying on a load-time value.
- When many consumers share one loaded object, compute in the object itself rather than in each consumer's initialization: the object owns the source property, and a consumer that forgets the call reads zeros.
- If the derivation reads other objects, check that they are loaded when `PostLoad` runs; this guidance covers derivations from the object's own properties.
- The repeated call is often also a mutation of shared state during gameplay. The move removes that, but it is a side effect worth stating, not the main saving.

## Checks

- List every reader of the derived members and every caller of the derivation. Confirm each reader runs after one of the initialization paths.
- Confirm no runtime code writes the source property.
- Run a consumer that depends on the derived values against objects loaded from disk (a play-in-editor or automation run that loads the real assets). Remove the load-time call once and confirm that run fails, then restore it.
- If tests create the class with `NewObject`, check that they call the derivation or go through the object's load path.

## Evidence

- Engine source, Unreal Engine 5.8, read 2026-12-04: `Engine/Source/Runtime/CoreUObject/Private/UObject/UObjectGlobals.cpp` line 3763, `StaticAllocateObject` calls `FMemory::Memzero` on the object's memory before constructing `UObjectBase`.
- Engine source, Unreal Engine 5.8, read 2026-12-04: `Engine/Source/Runtime/CoreUObject/Public/UObject/Object.h` lines 341-346, the `PostLoad` declaration comment states it is not called for newly created objects and by default runs on the game thread.
- Task check 2026-12-04 (read-only design analysis in an Unreal Engine 5.8 game project): a data asset class kept six enum classifications derived from its serialized type field in non-reflected members without default initializers. The editor import function computed them, and a server event handler recomputed them for every objective on every gameplay event. No other runtime path set them, so removing the per-event call without a load-time replacement would have left every classification at `None` and stopped all matching. The project had precedents that refresh derived members in `PostLoad`, `PostDuplicate`, `PostEditChangeProperty` and `PostEditUndo`. No code was changed, built or run.
