---
id: K-CODE-SORTED-SNAPSHOT-READS
title: Which reads of a sorted container copy can drop the sort, and what else to check on a count-then-consume path
summary: A sum or presence test over a container gives the same result in any order, so it can iterate the live container instead of a sorted copy; keep the sorted pass only where the order picks which element is changed first, and count per-element update notifications in the same loop, which can cost more than the reads being removed.
kind: method
scope: C++ game code, especially Unreal Engine, where a helper returns a copied and sorted snapshot of a keyed container and count and consume helpers call it several times per operation; read-only design analysis, not a measured optimization
keywords: [sorted snapshot, copy and sort, count then consume, hot path, iteration order, TMap, TMap::KeySort, TMap::ValueSort, authority gate, HasAuthority, consume order, stack order, notification per element, OnItemsUpdated, refusal after decrement, CanRemove, 정렬 복사본, 개수 세기, 소비 순서, 핫패스]
status: active
checked_at: "2026-12-07"
context:
  engine: Unreal Engine 5.8
  language: C++20
relations:
  derived_from: [K-CODE-REFACTOR-CANDIDATE-SURVEY]
---

# Which reads of a sorted container copy can drop the sort, and what else to check on a count-then-consume path

## Guidance

A common shape: a container stores elements in a keyed map, and a helper returns a copy keyed by position and sorted by position. Count helpers and consume helpers both call it, and a wrapper over several containers counts the total, counts each container again, then calls each container's consume, which counts once more before its own sorted pass. Each call copies every element and sorts.

Split the callers by what they read:

- **Order-free reads.** A sum, a maximum or a "does any element match" test gives the same answer in any order. Iterate the live map directly with a const reference loop. No copy and no sort are needed.
- **Order-dependent reads.** A consume that drains "the first matching stack" depends on the order. Keep exactly one ordered pass there, and keep the current ordering rule (for example lowest position first, plain stacks before container contents, containers in their list order) so the element that is drained does not change.
- **Wrapper recounts.** Once the per-container count is cheap, the wrapper can pass its remaining amount straight to each container's consume and subtract what it returns; the per-container consume already clamps to what it holds. The result stays the same.

`TMap` iteration follows its internal pair array. `TMap::KeySort` and `TMap::ValueSort` sort that pair array and rebuild the hash, so a sorted copy iterates in sorted order while the live map does not promise any order. Code that needs positional order must sort or walk its position index explicitly.

Also count what the consume loop does per element. An update helper that notifies listeners after each element change, and a remove helper that notifies again, can rebuild a whole replication snapshot per notification. On a server that can cost more than the reads being optimized. Batching those notifications changes how many events listeners see, so it is a behavior change for every listener and belongs in its own change.

## Applicability and exceptions

Dropping the sort is exact only when every element in the live map is also in the copy. Check how elements enter the map: if an element is added to the map only after it receives a position, the two sets match. If the copy is keyed by position and several elements can share an invalid position, the copy silently drops elements and the live count differs; treat that as an inconsistent-state difference and say so.

A refusal path inside a consume loop can make the consumed count larger than what was removed (the counter is decremented before a deferred remove that is then refused). Before calling that a defect, read the gate the deferred remove actually calls. A remove gate may test only that the element exists, with locks enforced by a higher layer that the consume path never goes through; then the refusal is reachable only after an earlier consistency failure.

## Checks

- List every caller of the count and consume helpers and mark each order-free or order-dependent. Confirm none is exposed to visual scripting before treating the native list as complete.
- For a hot-path claim that names several machines (server and predicting client), find the authority gate of each mutating caller separately from read-only callers. A count can run on clients while the consume runs only with authority.
- Pin the current consume order in a unit test before changing it: elements split across two containers, more than one stack consumed, plain stacks and container contents, and the drained element and remaining counts checked by identity. The test should pass before and after a behavior-neutral change.
- For a claimed refusal-after-decrement inflation, read the remove gate and its overrides. If the gate tests only existence, record the claim as unreachable in normal state rather than as a bug.

## Evidence

- Task check 2026-12-07 (read-only investigation in a roughly 1M-line Unreal Engine 5.8 game): a candidate said one ammo consume ran the copy-and-sort helper four times per inventory on the server and the predicting client. Reading the code confirmed four calls per inventory holding the item, plus one more snapshot rebuild per updated or removed stack through the update notification on authority. The consume callers were all behind an authority gate; only count callers ran on clients. The candidate's refusal-after-decrement inflation was not reachable: the remove gate had no overrides and tested only that the item existed, and item locks were checked by higher-layer movement code. Only the per-container consume depended on order. No code was changed or run and no cost was measured.
- `TMap::KeySort` and `TMap::ValueSort`: Unreal Engine 5.8 `Engine/Source/Runtime/Core/Public/Containers/Map.h.inl` lines 1085-1093 and 1111 (the comment says it sorts the pairs array and rebuilds the hash).
