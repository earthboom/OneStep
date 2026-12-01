---
id: K-GAME-EXTRACTION-SESSION-LIFECYCLE
title: Trace an extraction match from lobby selection to persistent inventory
summary: Map matchmaking, session placement, world readiness, individual exits and account settlement separately. Compare the carried item before entry, at exit and after the next login.
kind: method
scope: Multiplayer extraction games with persistent possessions and independently hosted match sessions
keywords: [extraction game, match lifecycle, lobby, matchmaking, placement, world readiness, extraction, settlement, inventory, 탈출 게임, 게임 흐름, 로비, 정산]
status: active
checked_at: '2026-12-01'
---

# Trace an extraction match from lobby selection to persistent inventory

## Guidance

Follow one player and one item across the session. Record the selected rules, match ticket, assigned session, actual connection and first playable world. During play distinguish the authority for combat and loot from the view shown to the client. At an exit record whether the player advanced to another floor, spectated, or finished. Reload the persistent inventory to establish what carried forward.

## Applicability and exceptions

Match formation and server placement can run inside the same service. Some games reuse a running world or host a tutorial locally. A spectator, late joiner and returning player may have different inventory entitlements even in the same map. Record each mode's actual ownership and transition.

## Checks

Start with one successful extraction and compare death, floor travel, disconnect and observer-only play where supported. At each transition record the previous owner, the next owner, the success signal, and one invariant such as a carried item's identity or an unchanged spectator inventory. For repeated submission compare durable account state and the reply. The user-visible return to the lobby can occur at a different point from persistence.

## Evidence

AWS documents grouping, placement, readiness and direct connection as distinct parts of one hosting model. Following the player's possessions through outcome and reload is an investigation method. The expected item policy and persistence guarantee require evidence from each game. [How game session hosting works](https://docs.aws.amazon.com/gameliftservers/latest/developerguide/gamelift-howitworks.html)