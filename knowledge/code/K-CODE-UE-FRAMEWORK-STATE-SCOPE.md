---
id: "K-CODE-UE-FRAMEWORK-STATE-SCOPE"
title: "Place gameplay state by writer, audience and reset point"
summary: "Select a lifetime and audience independently. Assign one writer and record which transition invalidates each value."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["GameMode","GameState","PlayerState","PlayerController","Pawn","UGameInstanceSubsystem","ULocalPlayerSubsystem","Gameplay Framework","상태 관리","맵 이동","리스폰","생명주기"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-CPP-GAMEPLAY-FRAMEWORK"]}
---

# Place gameplay state by writer, audience and reset point

## Guidance

Select a lifetime and audience independently. Assign one writer and record which transition invalidates each value.

GameMode runs match rules on the server. GameState carries shared match facts. PlayerState fits player facts that should outlive a Pawn. A PlayerController handles control requests. The Pawn represents the current body. A UGameInstanceSubsystem follows one game instance across maps. A ULocalPlayerSubsystem follows one local player. Neither lifetime defines network visibility.

## Applicability and exceptions

Round scores can survive respawn but reset in the same World. Seamless travel may carry selected actors. Define reset separately from construction.

## Checks

Give two players different scores. Replace one Pawn, travel, reconnect and start another round. Compare each view with the server after each step. Repeat with two local players.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Gameplay Framework - core classes](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-framework-in-unreal-engine)
- [Epic Game Mode and Game State - server and clients](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-mode-and-game-state-in-unreal-engine)
- [Epic Programming Subsystems - lifetimes](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine)
- [Epic Travelling in Multiplayer - seamless travel](https://dev.epicgames.com/documentation/en-us/unreal-engine/travelling-in-multiplayer-in-unreal-engine)

See also [K-CODE-CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.md).
