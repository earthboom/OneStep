---
id: "K-CODE-UE-RPC-OWNING-CONNECTION"
title: "Separate RPC routing from gameplay decisions"
summary: "Trace the calling machine, actor owner and owning connection before diagnosing a missing RPC. Validate gameplay conditions at the deciding end."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["owning connection","Server RPC","Client RPC","ownership","authority","PlayerController","possession","relevancy","소유 연결","요청 누락","서버 판정"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-FRAMEWORK-STATE-SCOPE"]}
---

# Separate RPC routing from gameplay decisions

## Guidance

Trace the calling machine, actor owner and owning connection before diagnosing a missing RPC. Validate gameplay conditions at the deciding end.

The owning connection follows the actor's owning PlayerController. It affects RPC execution and relevancy. Route a player's intent through a replicated actor that player owns, such as their PlayerController. The server checks the requested action against current state and publishes the outcome to the intended audience. A Client RPC targets the owning connection when one exists.

## Applicability and exceptions

An actor's owner can change on possession. A standalone success cannot establish routing. Reliability does not fix a mismatched connection or restore past events for late joiners.

## Checks

Use a server and two clients. Send the same request through owned and unowned actors, then swap Pawns. Compare arrival, acceptance, server mutation count and the two resulting views against the RPC execution table.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Actor Owner and Owning Connection - ownership](https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-owner-and-owning-connection-in-unreal-engine)
- [Epic Remote Procedure Calls - execution matrix](https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-procedure-calls-in-unreal-engine)
- [Epic Game Mode and Game State - server and clients](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-mode-and-game-state-in-unreal-engine)

See also [K-CODE-UE-FRAMEWORK-STATE-SCOPE](K-CODE-UE-FRAMEWORK-STATE-SCOPE.md).
