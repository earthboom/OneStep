---
id: "K-CODE-UE-REPNOTIFY-ORDER"
title: "Rebuild current state when RepNotify and RPC order varies"
summary: "Replicate durable facts for late join. Track processed revisions separately if every transition matters."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["OnRep","RepNotify","ReplicatedUsing","RPC","replication","late join","snapshot","멱등성","늦은 접속","상태 동기화","이벤트 이력"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-DATA-INVARIANTS"]}
---

# Rebuild current state when RepNotify and RPC order varies

## Guidance

Replicate durable facts for late join. Track processed revisions separately if every transition matters.

ReplicatedUsing names a RepNotify callback. Different properties have no deterministic OnRep order. Reliable RPC ordering on one actor does not establish cross-actor order. Group tightly related fields in a single replicated struct when practical. Re-evaluate dependencies on each arrival. Apply only a coherent snapshot and compare against the last successfully applied identity, including a session or sequence when values repeat.

## Applicability and exceptions

A snapshot cannot reconstruct every intervening event. If replay is required define a bounded history, cursor, gap recovery and retention policy. Skip historical cosmetics for a newcomer unless replay is intended.

## Checks

Deliver A and B in either order with a duplicate, join after three updates and repeat an old value in a new session. Assert final state, event count and no premature publication separately.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Replicated Object Execution Order - RepNotify and RPCs](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicated-object-execution-order-in-unreal-engine)
- [Epic Replicate Actor Properties - ReplicatedUsing](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine)
- [Epic Network Emulation - packet settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine)

See also [K-CODE-DATA-INVARIANTS](K-CODE-DATA-INVARIANTS.md).
