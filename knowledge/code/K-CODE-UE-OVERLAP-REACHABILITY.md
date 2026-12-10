---
id: K-CODE-UE-OVERLAP-REACHABILITY
title: Can an actor in a given state ever begin overlapping an Unreal trigger, and what must be read to decide
summary: Unreal generates a component overlap only when both components generate overlap events, have query collision and the smaller of their two responses to each other's object type is Overlap; to decide whether a dead, hidden or retired actor can reach a trigger handler, read the profiles in force at runtime on every primitive of both actors, not the class default.
kind: method
scope: Unreal Engine 5 primitive component overlap events (OnComponentBeginOverlap, ReceiveActorBeginOverlap) used as gameplay triggers, when deciding whether a missing state check in the overlap handler is reachable; checked against Unreal Engine 5.8 source
keywords: [overlap reachability, OnComponentBeginOverlap, ReceiveActorBeginOverlap, USceneComponent::GetCollisionResponseToComponent, UPrimitiveComponent::SetCollisionProfileName, bUpdateOverlaps, GetGenerateOverlapEvents, ECollisionResponse, ECR_Ignore, ECR_Overlap, ECR_Block, collision object type, collision profile, DefaultChannelResponses, corpse collision, dead pawn, trigger volume, missing guard, 겹침, 오버랩, 콜리전 프로파일, 트리거]
status: active
checked_at: "2026-12-09"
context:
  engine: Unreal Engine 5.8
relations:
  requires: [K-CODE-UE-BLUEPRINT-STATE-TRACE]
---

## Guidance

A trigger handler often trusts that only an eligible actor can reach it, for example that a dead character never walks into an exit. Before calling a missing eligibility check a live bug or only a consistency fix, decide whether an ineligible actor can begin the overlap at all.

Unreal computes the response between two components as the minimum of two values: component A's response to B's object type, and B's response to A's object type (Ignore < Overlap < Block). An overlap event needs that minimum to be exactly Overlap, both components to have `GetGenerateOverlapEvents()` true, and query collision enabled on both. A channel a profile does not list takes the project default for that channel (`DefaultChannelResponses` in the engine config), which for custom channels is often Ignore.

Read these values from the state that matters:

1. **The trigger's runtime profile.** Many triggers are authored with `NoCollision` and switch profile when they open (`SetCollisionProfileName` with `bUpdateOverlaps` true, which reevaluates overlaps against everything already inside). The class default object type is then irrelevant; read the profile name the graph or code sets and that profile's object type and responses.
2. **Every primitive of the actor in the ineligible state.** The capsule is not the only body: meshes, attached item meshes and hit volumes also produce `OtherActor` overlaps. For each, read the profile set when the actor enters the state (death, retirement, spectating), on the machine that runs the handler. A client-only ragdoll profile does not matter for a server-only handler.
3. **The ordering between the state change and the profile switch.** If the eligibility flag flips in one call and the collision profile changes in a later frame, an overlap can begin in between. Check that both happen in the same synchronous call path.
4. **Other ways to enter the same function.** An overlap may be unreachable while a console command, debug command or scripted call reaches the same handler or the function it calls.

If every path is closed, the missing check is a consistency fix; still prefer putting the check where the irreversible state change happens, so a later caller or a collision edit does not reopen it.

## Applicability and exceptions

- The engine code comment in `GetCollisionResponseToComponent` describes a special case for static object types, but in Unreal Engine 5.8 the function body returns the plain minimum. Do not rely on the comment.
- `GetCollisionResponseToComponent` returns Ignore when either component has `NoCollision`.
- Sweeps and traces are separate from overlap events; a query by channel or object type can still find an actor whose profile ignores the trigger's object type.
- Profiles and default channel responses are project configuration; a profile edited through `EditProfiles` lines merges with its base definition. Read both.
- Checked by reading Unreal Engine 5.8 source and one project's configuration and Blueprint text. Runtime behavior in a running world was not tested in that check.

## Checks

- Write a small table: trigger runtime object type and response to the actor's type, and for each actor primitive in the ineligible state its object type and response to the trigger's type. The pair minimum decides.
- Confirm the trigger graph's overlap path (authority switch, casts, tag queries) and what the handler's return value changes, such as an exit slot count.
- Confirm the state flag and the collision change happen in one call, or find the frame gap.
- Search every caller of the guarded function, including debug and GM command handlers, before concluding the bad input is unreachable.
- A static automation test that asserts the profile pair stays non-overlapping is a cheap guard when the design relies on it; it is unnecessary once the eligibility check sits in the function itself.

## Evidence

- Unreal Engine 5.8 source, `Engine/Source/Runtime/Engine/Private/Components/SceneComponent.cpp` lines 3070-3096: `USceneComponent::GetCollisionResponseToComponent` returns Ignore when either component has no collision, otherwise `FMath::Min(MyResponse, OtherResponse)` of the two components' responses to each other's object type. Read 2026-12-09.
- Same engine, `Engine/Source/Runtime/Engine/Private/Components/PrimitiveComponent.cpp` lines 223-231: `CanComponentsGenerateOverlap` requires both components' `GetGenerateOverlapEvents()` and a component-to-component response equal to `ECR_Overlap`. Read 2026-12-09.
- Same engine, `Engine/Source/Runtime/Engine/Classes/Engine/EngineTypes.h` lines 1348-1350: enum order `ECR_Ignore`, `ECR_Overlap`, `ECR_Block`. Read 2026-12-09.
- Task check 2026-12-09 (read-only investigation in one game project; project names stay there): an exit trigger handler lacked an eligibility check. The trigger's class default was `NoCollision` with a static object type; its graph switched it at open to a profile whose object type was a character-only channel. The dead player's server capsule profile ignored that channel and the server mesh had `NoCollision`, and the death state and profile change ran in one call, so a corpse could not reach the handler. A debug command reached the function that committed the state without the check, so a check inside that function was recommended over one in the handler.
