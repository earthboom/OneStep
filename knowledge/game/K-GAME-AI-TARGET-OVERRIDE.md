---
id: K-GAME-AI-TARGET-OVERRIDE
title: "How should a temporary targeting rule change the current AI target?"
summary: "Give command, temporary status and ordinary targeting rules explicit precedence. Feed a selector eligible candidates and state which branch writes or clears the current target."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["Behavior Tree","candidate filter","targeting override","Blackboard","어그로","표적 선택","강제 대상"]
kind: method
status: active
checked_at: '2026-12-01'
---

# How should a temporary targeting rule change the current AI target?

## Guidance

Give command, temporary status and ordinary targeting rules explicit precedence. Feed a selector eligible candidates and state which branch writes or clears the current target.

## Applicability and exceptions

Decide target eligibility, ranking, empty-set behavior and what happens when a status ends. A task that completes successfully may still have produced no valid target.

## Checks

Run ordinary and override selection against the same candidates, then remove all candidates while the override remains. Read both task result and target before the next action.

## Evidence

A saved selector, a status-specific task graph and the native target path were inspected. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
