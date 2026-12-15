---
id: K-CODE-UE-GAS-EVENT-CONTAINER-DELEGATE-COST
title: What does a broad gameplay event tag container subscription cost in Unreal GAS, and how narrow should it be?
summary: UAbilitySystemComponent::HandleGameplayEvent copies the whole list of tag container event delegates on every event and broadcasts each entry whose container matches the event tag, so a subscription to a root or broad parent tag is invoked, with its payload handling, for every child event on that component. Subscribe with the subtree roots or exact tags the handler itself matches, and take the payload by const reference.
kind: reference
scope: Unreal Engine 5 Gameplay Ability System gameplay events on an ability system component; engine source reading, cost not measured
keywords: [UAbilitySystemComponent::HandleGameplayEvent, AddGameplayEventTagContainerDelegate, RemoveGameplayEventTagContainerDelegate, GameplayEventTagContainerDelegates, GenericGameplayEventCallbacks, FGameplayEventData, FGameplayEventMulticastDelegate, FGameplayEventTagMulticastDelegate, SendGameplayEventToActor, FGameplayTag::MatchesAny, FGameplayTagContainer::HasAny, FGameplayTagContainer::AddTag, FGameplayTagContainer::AddTagFast, ExtractParentTags, ParentTags, hierarchical tag match, exact tag match, parent tag subscription, root tag, subtree root, payload copy, event fan-out, dispatch order, multicast broadcast order, invocation order, mutation check, possession, 게임플레이 이벤트, 구독, 루트 태그, 하위 트리]
status: active
checked_at: "2026-12-14"
context:
  engine: Unreal Engine 5.8 (release/5.8.0p5 source)
---

## Guidance

`UAbilitySystemComponent::HandleGameplayEvent` delivers one event in three stages, in this order: abilities triggered by the tag or its parents, exact-tag delegates in `GenericGameplayEventCallbacks`, and tag container delegates in `GameplayEventTagContainerDelegates`. For the last stage it copies the whole array of container and multicast delegate pairs, then broadcasts every pair whose container is empty or contains a tag that the event tag matches. `FGameplayTag::MatchesAny` is hierarchical, so a container holding a parent tag matches every descendant.

A listener registered with a root or broad parent tag therefore:

- runs on every event under that tag on that component, including the many it ignores after a tag check in the handler,
- adds one pair to the array that every event on the component copies, and
- pays whatever its own wrapper does with the payload. A wrapper delegate that takes `FGameplayEventData` by value deep-copies its tag containers and context handle per call. Payloads built from aggregated captured tags (for example a damage execution that sends the source and target tag sets) make each copy large.

Give the subscription the same shape as the handler's own matching:

- When the handler branches with hierarchical checks (`MatchesTag` on a lane or group parent), subscribe with those subtree roots. The delivered set is then exactly the set the handler can act on, and the listener stays in the same dispatch stage.
- Register exact tags only when the handler matches exact tags. Exact registration moves the callback into the earlier exact-tag stage, ahead of every container listener on the same event, and drops events that content sends with a bare parent tag the handler used to act on.

Pass the payload through by const reference in project wrappers.

## Applicability and exceptions

- A broad subscription is the right choice when the handler really needs most child events, for example a logger or a debug view. Then keep its handler cheap.
- Narrowing is a behavior change only if the handler reacted to a tag outside the new containers. List the tags the handler branches on, and include data-driven or Blueprint tags before narrowing.
- Narrowing does not remove the pair from the array every event copies. A single root tag has no parents, so its container carries an empty parent array; several subtree roots give the container a non-empty parent array, because both `AddTag` and `AddTagFast` extract parent tags. Each event's pair copy then grows by one array, while the listener stops copying payloads for unrelated events. `MatchesAny` reads only the subscription container's explicit tags, so those parents serve no matching purpose. Measure when the margin matters.
- Changing a listener's container also changes its call order inside the container stage. `AddGameplayEventTagContainerDelegate` reuses the pair whose container is equal, so every listener registered with the same container shares one multicast delegate, and a multicast broadcast calls the most recently added delegate first. A listener that leaves a shared broad container for its own narrowed container now runs at its own pair's array position, which can put it before or after listeners that still share the broad container. Check the other listeners on the same container, including Blueprint overrides of their event handlers, for handling of the narrowed tags before claiming the order does not matter.
- Engine changes to the dispatch (for example taking a snapshot only of matching pairs) reduce the copy cost for every listener but not the handler calls. Fix listener breadth first, then measure whether an engine patch is still worth it.
- Before skipping the subscription for a class of owners that "has no input" (AI-controlled pawns), check whether control can change after registration, for example a player possessing an existing AI pawn, and whether the handler also maintains owned tags that other logic reads on those owners. Skipping at registration time then breaks the later controller.

## Checks

- Find every container subscription and the tags it uses. Flag root tags and top-level parents.
- For each flagged handler, list the tags it acts on and confirm the narrowed containers cover them.
- Search authored assets, not only code, for every tag spelling under the narrowed subtrees, including bare parent tags: animation notify payloads and Blueprint pins can send a parent tag that a hierarchical branch handles.
- Count events per hit or action on a busy component (for example in Unreal Insights or with a temporary counter) to rank candidates.
- Test that each event the handler acts on, including a bare parent tag that content sends, still arrives after narrowing. Because narrowing preserves behavior, such a test also passes before the change; prove it discriminates by running it against the rejected alternatives (exact leaf registration, a container missing one subtree) and confirming each fails on its own assertion.

## Evidence

- Unreal Engine 5.8 source (release/5.8.0p5), read 2026-12-10 and 2026-12-14: `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Private/AbilitySystemComponent_Abilities.cpp` lines 2564-2604. Parent-tag ability triggers are walked with `RequestDirectParent`; the exact-tag delegate is copied and broadcast before the container stage; `GameplayEventTagContainerDelegates` is copied into a local array, and each pair is broadcast when its container is empty or `EventTag.MatchesAny(Key)` holds. Lines 2628-2643: `RemoveGameplayEventTagContainerDelegate` finds the pair by container equality.
- Unreal Engine 5.8 source, read 2026-12-14: `Engine/Source/Runtime/GameplayTags/Private/GameplayTagContainer.cpp` lines 808-825 (`AddTag` and `AddTagFast` both call `ExtractParentTags` into `ParentTags`), 631-640 (container equality compares explicit tags only), 1255-1263 (`FGameplayTag::MatchesAny` tests the tag's node container with `HasAny`); `Engine/Source/Runtime/GameplayTags/Classes/GameplayTagContainer.h` lines 333-347 (`HasAny` iterates only the checked container's explicit `GameplayTags`).
- Task check 2026-12-10 (read-only survey of an Unreal Engine 5.8 game project): an input component present on every character subscribed with the root event tag but acted on three narrow subtrees, and its wrapper copied the payload by value; a single damage execution sent several events. Nothing was changed or measured.
- Task check 2026-12-14 (read-only design of the narrowing for the same component): the handler branched hierarchically on lane parents, and one authored montage sent a bare lane parent tag that clears that lane, so exact leaf registration would have changed behavior while subtree roots preserved it. The component sat on several hundred AI-controlled pawn Blueprints, and a player could possess an existing AI pawn after its registration, so skipping the subscription for AI owners was deferred. The damage execution's payload carried the aggregated source and target tag sets. Nothing was changed or measured.
- Unreal Engine 5.8 source, read 2026-12-14: `AbilitySystemComponent_Abilities.cpp` lines 2606-2626 (`AddGameplayEventTagContainerDelegate` adds to the existing pair whose container compares equal, otherwise appends a new pair); `Engine/Source/Runtime/Core/Public/Delegates/MulticastDelegateBase.h` lines 288-318 (`Broadcast` walks the invocation list from the last entry to the first).
- Task check 2026-12-14 (implementation in the same project, network PIE automation): the component was narrowed to its three subtree roots with non-exact registration. Behavior tests passed on the old root subscription and on the narrowed one; exact leaf registration failed only the bare-parent-tag assertion, and a container without the spell subtrees failed only the spell assertion. Another listener still on the root container handled none of the narrowed tags in code, and its one Blueprint child did not override the event handler. Dispatch cost was not measured.
- Epic API reference: https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/GameplayAbilities/UAbilitySystemComponent/AddGameplayEventTagContainerDelegate
