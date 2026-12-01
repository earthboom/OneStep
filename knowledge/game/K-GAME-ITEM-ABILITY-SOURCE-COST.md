---
id: K-GAME-ITEM-ABILITY-SOURCE-COST
title: "How can a scroll and a learned ability share behavior but charge the correct source?"
summary: "Share the effect definition. Carry the originating item or slot instance through activation and give its owner a clear cost commitment point."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["item ability","cast source","charge consumption","channel","scroll","소비 아이템","시전 출처","스택"]
kind: method
status: active
checked_at: '2026-12-01'
---

# How can a scroll and a learned ability share behavior but charge the correct source?

## Guidance

Share the effect definition. Carry the originating item or slot instance through activation and give its owner a clear cost commitment point.

## Applicability and exceptions

Taking the final charge may end the ability during cleanup. Mark a pending consumption handled before the operation that can re-enter, and define recovery separately if durable inventory mutation fails.

## Checks

Equip both a learned and an item copy of one ability. Check one effect and one charge from the origin. Compare cancellation before commitment, after commitment and on the last stack.

## Evidence

Item and spell rows, saved ability Blueprints and native source selection and stack removal were inspected. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
