---
id: K-CODE-SKIP-NOOP-NOTIFYING-UPDATE
title: When can a read-first guard skip a copy-compare-notify update without changing behavior?
summary: An update function that copies the whole record, runs a caller's mutator, compares old and new, and notifies only on inequality can be skipped when a cheap read shows the mutator would write the value already stored, or when the mutator's input batch is empty and its empty branch writes nothing, provided the record's equality is reflexive over the compared fields, the update has no other side effect the skip loses, and the missing-record path still reaches the original error handling. The skipped case is usually the most expensive one, because no early field mismatch stops the comparison.
kind: method
scope: C++ game and service code with a central record store whose update operation snapshots the record, applies a mutator callback and broadcasts a change event only when the record differs; read-only design analysis, not a measured optimization
keywords: [read before write, no-op update, idempotent setter, change notification, broadcast on change, copy and compare, snapshot, operator==, reflexive equality, NaN, IEEE 754, short-circuit evaluation, logical AND, deep copy, hot path, per-hit, TFunction, TFunctionRef, UStruct CompareScriptStruct, ensure, verbose log, empty batch, IsEmpty, append mutator, guard placement, missing-record assertion, scoped log capture, trace assertion, positive control, 변경 알림, 복사 비교, 핫패스]
status: active
checked_at: "2026-12-04"
context:
  language: C++20
  engine: Unreal Engine 5.8
---

## Guidance

A common store shape is `Update(Id, Mutator)`: find the record, copy it as `Old`, run `Mutator(Record)`, compare `Old` with the record, and notify listeners only when they differ. A caller that sets a flag on every event (every hit, every tick) pays for the copy and the comparison each time, although only the first call changes anything.

Guard the call with a read through the store's existing const getter: skip `Update` when the stored value already equals the value the mutator would write. This adds no public surface and keeps one owner for the value. The guard reads the live value at each call, so it stays correct even when some other path resets the value later in the record's life.

The saving is larger than it looks. A field-by-field equality chained with `&&` stops at the first mismatch. When the mutator really changes the flag, the comparison stops at that field. When the flag is already set, every compared field matches and the comparison walks all of them, including nested arrays. So the case the guard removes is the expensive one: a deep copy, a full comparison and the destruction of the copy.

**Empty input variant.** A caller that collects matches for an event (records, counters, objectives) and then always calls `Update` with a mutator that merges the collection pays the same copy and comparison when nothing matched. Guard on the collection instead: return before `Update` when it is empty. The skip is exact when the mutator's empty branch writes nothing observable. Read that branch: an assignment of an empty array to an empty array, a loop over zero elements and an append of nothing change no compared field.

## Applicability and exceptions

The skip is behavior preserving only when all of these hold. Check each one in the update function and in the record type.

- **The mutator is a pure assignment of one known value, or a merge whose input is empty.** A mutator that also appends, counts or reads other state is not a no-op when the target value is already present. A merge is a no-op only for empty input, and only if its empty branch has no other write.
- **Equality is reflexive for every compared field.** A copy compares equal to its source only if every field's `==` does. A floating-point field holding NaN compares unequal to itself (IEEE 754), so the old path would notify on every call and the guard would remove those notifications. A custom `operator==` that is not reflexive, or a reflection-based struct comparison over a property type whose identity test can fail for copies, has the same effect. Read each compared element type's `==`; state NaN-free values as an assumption when they cannot be checked.
- **The update has no other observable side effect on the no-op path.** Look for logs, trace scopes, statistics and error checks inside `Update`. A verbose log that prints old and new is lost on skipped calls; that is usually acceptable but should be stated. Keep the missing-record behavior: if `Update` raises an assertion or error when the record is absent, let a null read fall through to `Update` instead of returning silently, unless changing that behavior is intended.
- **A guard keyed on the input also skips the missing-record path.** When the caller collects nothing because the record is missing, its collection is empty, so an empty-input guard no longer reaches the assertion or error inside `Update`. The same holds for an invalid key that the caller rejects silently before collecting. Decide this explicitly: either raise the error at the caller's own missing-record check, or keep reaching `Update` for that case, and state the diagnostic change.
- **Nothing between the read and the update can change the record.** The guard assumes the read and the update run on the same thread with no re-entrant mutation in between.

Do not widen this into a store-wide change (for example a mutator that returns "changed" so `Update` can skip the comparison) inside the same small change: that alters the store's public contract for every caller and belongs to its own task.

## Checks

- Enumerate every writer of the field and every reader of it and of the store's change event. The guard must not change what any reader sees at any time.
- Confirm the notification condition is "old differs from new" and list the compared fields; read the `==` of each compared element type for reflexivity.
- Keep the missing-record path identical (fall through to the update when the read returns null). For the empty-input variant, list the caller's early returns (missing record, invalid key) and say which diagnostic each now raises.
- For the empty-input variant, also check whether the store's equality compares the merged field at all. If it does not, a non-empty merge never notifies either, but the empty-input skip does not depend on that: the empty branch changes nothing, so the old and new records are equal under any field set.
- Test the observable contract, not the call count: after the first event the value is set and exactly one change notification carried the transition; after later events the value is still set. Assert on every side that consumes the value (server state and any replicated or downstream copy).
- When the skip changes no observable value, assert the path trace as well. If `Update` writes a log line on every call, raise that log category's verbosity in a capture scoped to the event and count the line: zero for an event the guard skips, one for an event that does change the record. The positive case keeps the zero from passing when the capture or the log line is broken.
- Because the contract is unchanged, value assertions pass before and after the change; only the trace assertion tells them apart. Show that the test can fail by running it once with the guard deliberately broken (for example inverted), and restore the guard.
- Measure the cost with an existing profiler scope around `Update` (call count and inclusive time during a representative load) before claiming a size; the copy cost depends on how many heap-owning members are non-empty.

## Evidence

- Task check 2026-12-03 (read-only design analysis in an Unreal Engine 5.8 game project): a damage calculation called the user store's `Update` with a "set damaged flag" mutator on every health loss. The store copied the whole user record (about 45 heap-owning containers, several with nested arrays), compared it with a chained `&&` equality that does not short-circuit when the flag was already set, and broadcast only on inequality. Reading each compared element type's `operator==` found only memberwise comparisons; the remaining non-reflexive risk was a NaN in floating-point fields, recorded as an assumption. The store's verbose logs were runtime-gated and its missing-record path raised an `ensure`. No code was changed, built, run or measured in this check.
- Implementation check 2026-12-03 (same project, Unreal Engine 5.8 editor automation in network PIE with 0 ms and 150 ms packet lag): the read-first guard was added at the call site. Tests asserting the flag on the server and on the owning client, exactly one change notification carrying the transition across two hits, and a downstream quest condition that reads the flag passed with the guard and with the guard removed (the previous behavior), and failed with the guard inverted. The cost was not measured.
- Task check 2026-12-04 (read-only design analysis, same project): three game event handlers collected matching objective records and always called the user store's `Update` with a merge mutator, also when nothing matched. Reading the merge showed its empty branch assigns an empty array to an empty array or loops over nothing, with extra verbose logs only in editor builds. The handlers' shared collector returned early on a missing user with a log and then still called `Update`, whose `ensure` fired; an empty-input guard would skip that `ensure`. The store's equality did not compare the merged field, which made non-empty merges silent too, but the empty-input conclusion did not depend on it. No code was changed, built or run.
- Implementation check 2026-12-04 (same project, Unreal Engine 5.8 editor automation in network PIE, baseline packet lag): the empty-input guard was added inside the handlers' shared collector, which now raises an error log for a missing user or an invalid key instead of reaching the `ensure` inside `Update`. The tests counted the store's per-call verbose log in a scoped capture: zero for a non-matching item use and a non-matching interaction, one for matching ones, and the matching record rose by one. With the guard inverted, both the zero and the one assertions failed and the record did not rise. On the code before the change, the value assertions passed and the missing-user and invalid-key cases failed on the `ensure` and on the missing error log. The cost was not measured.
- Short-circuit evaluation of `&&`: C++ standard draft [expr.log.and], https://eel.is/c++draft/expr.log.and.
- NaN compares unordered and unequal to every value including itself: IEEE 754-2019 section 5.11; C++ floating-point comparison follows the implementation's IEC 60559 support, https://eel.is/c++draft/expr.rel.
- Reflection-based struct comparison: Unreal Engine 5.8 `Engine/Source/Runtime/CoreUObject/Private/UObject/Class.cpp` line 3663, `UScriptStruct::CompareScriptStruct` uses the native `Identical` when the struct declares one and otherwise compares each property with `FProperty::Identical_InContainer` (read 2026-12-03).
- Finding the candidate in the first place: see [K-CODE-REFACTOR-CANDIDATE-SURVEY](K-CODE-REFACTOR-CANDIDATE-SURVEY.md) ("Unused copies on a hot path").
