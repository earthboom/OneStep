---
id: K-GAME-ENCOUNTER-CONTRIBUTION-SETTLEMENT
title: "When should an encounter turn contribution history into a reward priority?"
summary: "Accumulate eligible contributions by stable identity during the encounter. At settlement choose the result once, clear temporary history and publish only what the reward interaction needs."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["encounter contribution","boss loot","party","attribution","reward priority","전투 기여도","누적 피해","루팅 우선권"]
kind: method
status: active
checked_at: '2026-12-01'
---

# When should an encounter turn contribution history into a reward priority?

## Guidance

Accumulate eligible contributions by stable identity during the encounter. At settlement choose the result once, clear temporary history and publish only what the reward interaction needs.

## Applicability and exceptions

Damage, healing, support, party membership, reset and tie rules are title-specific. Priority may change interaction duration, eligibility, distribution or presentation. Each implies a different player outcome.

## Checks

Give one player most damage and another the finishing hit. Compare the authoritative result and the values both players read. Test ties, encounter resets and a repeated interaction separately.

## Evidence

A boss Blueprint inherited a loot interaction ID and its parent graph resolved that ID into a native component. Combat contributions, the death-time selection and the duration reader were traced. A two-client network play-in-editor test passed with the largest contributor and the finishing player on opposite sides of the priority decision. Both clients agreed with the server on duration and conditional status. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
