---
id: K-GAME-LOOT-CONTAINER-VIEWERS
title: "How can multiple players see current contents of the same open container?"
summary: "Keep one authoritative inventory. Give each active viewer an initial view, propagate changes during the interaction, and disconnect the old source when viewing ends."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["shared container","loot","viewer subscription","inventory version","공유 상자","루팅","열람"]
kind: method
status: active
checked_at: '2026-12-01'
---

# How can multiple players see current contents of the same open container?

## Guidance

Keep one authoritative inventory. Give each active viewer an initial view, propagate changes during the interaction, and disconnect the old source when viewing ends.

## Applicability and exceptions

Choose access range, whether viewers may act concurrently, and snapshot or delta replication to suit the game. Per-viewer copies cost memory and bandwidth as viewers and slots grow.

## Checks

Open a container with two viewers. Move one item and read its stable ID on the source and both views. Close one view, reopen a different container and check for stale updates.

## Evidence

An interaction graph called the native opening flow. The server inventory and the per-viewer snapshot, subscriptions and widget consumers were traced. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
