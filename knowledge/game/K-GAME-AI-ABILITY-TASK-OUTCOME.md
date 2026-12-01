---
id: K-GAME-AI-ABILITY-TASK-OUTCOME
title: "How can enemies share state transitions and specialize combat behavior?"
summary: "Keep state entry and abort conditions in a common root. Each enemy selects its combat subtree and can share the task that submits the chosen attack."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["Behavior Tree","ability request","completion","GameplayTag","BT task","공격 요청","실행 완료","subtree","behavior slot","상태 전환","하위 트리"]
kind: method
status: active
checked_at: '2026-12-01'
---

# How can enemies share state transitions and specialize combat behavior?

## Guidance

Keep state entry and abort conditions in a common root. Each enemy selects its combat subtree and can share the task that submits the chosen attack.

## Applicability and exceptions

A tag can describe current state without identifying which activation ended. Distinguish request, accepted start, completion, interruption and whether the intended gameplay result occurred. Define what happens if a slot is empty or the state ends while the action is active.

## Checks

Give two enemy types the same idle subtree and different combat subtrees. Enter and leave combat, then reject one attack. Compare the active subtree, task result and actual start.

## Evidence

An authored combat subtree selected multiple actions with one task Blueprint. The native consumers and the scope of the task completion signal were reviewed. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
