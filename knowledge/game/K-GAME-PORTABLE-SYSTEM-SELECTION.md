---
id: K-GAME-PORTABLE-SYSTEM-SELECTION
title: Which parts of a game framework can another game reuse?
summary: Choose a candidate by the player or team problem it solves, then isolate its state owner, lifetime, game-specific inputs and the behavior a second project can verify.
kind: method
scope: Evaluating gameplay and tools designs for a new title before extracting shared code
keywords: [game architecture, framework reuse, portable game systems, pooled UI, ability modifiers, AI sleep, deterministic generation, asset residency, 게임 설계, 다른 게임, 프레임워크, 이식, 재사용]
status: active
checked_at: '2026-12-01'
---

# Which parts of a game framework can another game reuse?

## Guidance

Start with one concrete use in the receiving game. Identify the writer, the reader that depends on its result, the point at which the state is reset, and the smallest acceptance check. Keep game rules, engine bindings and storage adapters explicit. A bounded module with a known dependency graph is a candidate for a code port. A useful behavioral contract can also justify a new implementation on another engine.

| Problem | Part to carry across | Cost or condition that can change the decision |
|---|---|---|
| Authored settings feed gameplay | Stable row ID, build a candidate lookup, install only a complete validated lookup | Verify the scope of replacement across separate outputs |
| Late joins require equipment assets | Collect relevant IDs, request early, keep ownership until the match ends, check readiness at first use | Peak memory and missing-asset policy depend on session length |
| Multiple abilities influence one statistic | Give each provider an identity, query the matching context and remove only that provider's contribution | Repeated activations, stacking order and lookup cost vary |
| Multiple players observe the same NPC | Wake on first interest, sleep on last interest, restart from current state | Distant quests or simulation can require a separate awake reason |
| A networked screen edits a build | Keep a server-confirmed snapshot, a local draft and one submission point | Simultaneous writers need a conflict policy |
| A pooled cell changes its item | Store selection by stable item identity, reapply on bind, discard on logical removal | Model replacement and reused IDs require explicit cleanup |
| A modular world must reproduce a seed | Stabilize candidate order, plan constraints before filling slots, expose failed attempts | Generator version, content and random draw order are part of the input |
| Native and authored UI listen to one event | Use an owner-scoped subscription and match its lifetime to the listener | Reflection, graph nodes and dispatch allocations are engine-specific |
| A multi-step local operation can be rejected | Record completed reversible steps and undo them in reverse order | Durable writes across processes need a persistence and recovery contract |
| A team compares frame or tick budgets | Validate measurement windows and use an identical-build control before A/B | Replace workload-specific metrics and set thresholds from local variance |

## Applicability and exceptions

A small local toggle, a fixed list or a hand-built level may be cheaper to keep direct. Reuse the richer mechanism when the receiving game has the same lifetime, variability or failure mode. Runtime and editor module separation can reduce the work of a UE-to-UE port but a build and behavior check on the destination remain necessary.

## Checks

Change one input that should not affect the outcome. Reverse enumeration order with a fixed seed. Rebind a cell to another item between selection and display. Remove one of two providers. Release one of two observers. Then test a real boundary such as the last observer leaving, content replacement, a rejected edit or an incomplete measurement. Record the end value as well as the return or notification.

## Evidence

A private checkout review traced ten examples from writers to consumers. Two in-memory Java tests observed commit in registration order and reverse compensation after a business rejection. Twenty-four existing capture-validator tests passed. Other examples were code inspections. No destination game was benchmarked or integrated. [Procedural generation](K-GAME-TECH-DUNGEON.md) / [Asset import and residency](../code/K-CODE-UE-ASSET-IMPORT-RESIDENCY.md) / [Performance measurement](../code/K-CODE-PERFORMANCE-MEASUREMENT.md)
