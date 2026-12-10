---
id: K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS
title: Must a CanActivateAbility override handle a null OptionalRelevantTags, and how to audit the overrides
summary: In Unreal GAS the failure-tag output of UGameplayAbility::CanActivateAbility is optional and some engine callers pass null, so every override checks the pointer before adding or reading tags. Audit overrides by an explicit null comparison in the same function; passing the pointer on to the parent call is not a guard.
kind: reference
scope: Unreal Engine gameplay ability overrides of CanActivateAbility and of hooks with the same optional output (CheckCost, CheckCooldown, DoesAbilitySatisfyTagRequirements); checked against Unreal Engine 5.8 source only
keywords: [UGameplayAbility::CanActivateAbility, OptionalRelevantTags, FGameplayTagContainer, UAbilitySystemComponent::HasActivatableTriggeredAbility, UAbilitySystemComponent::InternalTryActivateAbility, UAbilitySystemComponent::AbilityFailedCallbacks, CheckCost, CheckCooldown, DoesAbilitySatisfyTagRequirements, optional out parameter, null dereference, failure tags, blocked reason, override audit, 실패 태그, 널 역참조, 선택적 출력 인자]
status: active
checked_at: "2026-12-02"
context:
  engine: Unreal Engine 5.8
  language: C++20
relations:
  derived_from: [K-CODE-REFACTOR-CANDIDATE-SURVEY]
---

# Must a CanActivateAbility override handle a null OptionalRelevantTags, and how to audit the overrides

## Guidance

`UGameplayAbility::CanActivateAbility(Handle, ActorInfo, SourceTags = nullptr, TargetTags = nullptr, OptionalRelevantTags = nullptr)` answers whether an ability can start now. Its last parameter is an optional output: a caller that wants to show why activation was refused passes a tag container, and the ability adds the tags that explain the refusal (a blocking tag, a missing required tag, a project reason tag). A caller that only needs yes or no may pass nothing, and the parameter is then null.

Unreal Engine 5.8 has both kinds of caller. The activation path (`UAbilitySystemComponent::InternalTryActivateAbility`), the remote activation path and the debug display pass a local container. `UAbilitySystemComponent::HasActivatableTriggeredAbility` calls the function with only the handle and actor info, so the container is null. A project override written while every project caller happened to pass a container therefore breaks as soon as a yes-or-no caller appears, such as an input pre-check, an AI decorator or that engine helper.

In every override, check the pointer before writing to it (`AddTag`, `AppendTags`) and before reading tags the parent call filled in (`HasAny`, `HasAnyExact`). A small helper that adds a tag only when the container exists keeps the write check in one place; a read still needs its own check. The same rule applies to the other hooks that take the same optional output (`CheckCost`, `CheckCooldown`, `DoesAbilitySatisfyTagRequirements`) and to project helpers that forward it.

## Applicability and exceptions

- The rule covers the whole inheritance chain. A guarded override still crashes when it calls a parent override that dereferences without a check.
- A caller can avoid the crash by passing a local container, but that protects one caller only. The engine declaration makes the parameter optional, so the override is the place that must accept null.
- Whether a null-passing caller actually reaches an unguarded override depends on the caller's own filters and on the parent checks that run before the dereference. Establish reachability separately; a currently unreachable path is not a reason to leave the dereference unguarded.
- Checked by reading Unreal Engine 5.8 source. Other engine versions were not checked.

## Checks

- List every override and every function that receives the parameter, then classify each dereference. Count it as guarded only when an explicit null comparison (`!= nullptr`, an early return on `== nullptr`, `if (Ptr)`, `&& Ptr`) precedes it in the same function. Passing the pointer on as an argument is not a guard: a text pattern that accepts `Ptr)` as a guard misclassifies every `Super::CanActivateAbility(..., OptionalRelevantTags)` line.
- Classify reads of parent-filled tags separately from writes. A write helper leaves the reads uncovered.
- List every caller and mark the ones that pass null, including engine helpers, AI decorators and tests. Record the search terms beside the list, and search for calls split across lines, which a single-line search misses.
- After a fix, keep the reason tags working for callers that pass a container: drive a refusal through the normal activation path (which passes a container) and assert that the failure callback (`UAbilitySystemComponent::AbilityFailedCallbacks`) carries the reason tag. Demonstrate the check by temporarily making the helper drop the tag and seeing the test fail. Run it at zero and added network latency.
- The null-passing half (call the override through a null-passing caller in a refusing state and assert it returns false) is a crash before the fix. Where the project rule keeps process-abort failure modes manual, put it on the manual checklist and automate the state that precedes it instead, for example whether the caller's precondition (a state tag present whenever the input pre-check runs) holds during the actions that trigger it.

## Evidence

- Unreal Engine 5.8 `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Public/Abilities/GameplayAbility.h` line 263: the declaration with `OptionalRelevantTags = nullptr`. Read 2026-12-02.
- Same plugin, `Private/AbilitySystemComponent_Abilities.cpp`: line 1817 (`InternalTryActivateAbility` passes `&InternalTryActivateAbilityFailureTags`), line 1665 (remote activation passes `&FailureTags`), lines 2473-2491 (`HasActivatableTriggeredAbility` calls `CanActivateAbility(Spec.Handle, ActorInfo)`). `Private/AbilitySystemComponent.cpp` line 3019 (debug display passes `&FailureTags`). Read 2026-12-02.
- Task check 2026-12-02 (read-only audit in one game project; project details stay there): ability overrides held 46 dereference lines of the parameter. A first text pattern counted 37 as guarded because it accepted the pointer passed to the parent call as a guard. Function-scoped manual classification gave 31 guarded and 15 unguarded lines in 11 overrides, two of the unguarded lines being reads of parent-filled tags. A candidate survey made three days earlier from the same tree had listed one guarded override as unguarded and missed four unguarded ones. The new null-passing input caller skipped one category of ability by its asset tag before calling, which changed which overrides it could reach. No code was changed or run, and runtime reachability stayed unverified.
- Implementation check 2026-12-02, same project, Unreal Engine 5.8, network PIE automation at 0 ms and 150 ms packet lag: a protected static helper on the project's ability base class replaced the 13 unguarded writes, and the 2 reads got an inline null check. A new scenario refused a reload on a full chamber through the normal input path and asserted the reason tag in the failure callback; it passed at both latencies, and with the helper temporarily changed to drop every tag it failed at both latencies (the refusal still happened, with an empty tag container). A temporary per-frame probe during a ranged attack found that the owning client always had the action state tag whenever the input pre-check's own disable tag was present (24 and 29 frames at 0 and 150 ms), so that scenario did not reach the null path; other actions were not probed. The null path itself was left to the manual checklist.
