---
id: K-GAME-GROUND-TARGET-COMMIT
title: "When should a ground-targeted ability recheck its placement?"
summary: "Predict placement for the aiming indicator. Sample again at confirmation and let the authority check the location that will actually receive the effect."
scope: Transfer from inspected multiplayer game code and saved Unreal assets. Adoption in a second game is untested.
keywords: ["ground targeting","placement preview","line of sight","confirm input","지면 조준","설치","시야"]
kind: method
status: active
checked_at: '2026-12-01'
---

# When should a ground-targeted ability recheck its placement?

## Guidance

Predict placement for the aiming indicator. Sample again at confirmation and let the authority check the location that will actually receive the effect.

## Applicability and exceptions

Carry the surface hit, candidate transform and validity rule across preview and commit. Verify the final point, including any offset. A marker may have been valid immediately before the camera or target moved.

## Checks

Move the aim behind a corner after a valid preview and just before confirmation. Check the confirmed coordinates, the rejection and the count of spawned effects. Repeat with a valid point.

## Evidence

A saved spell graph and its native targeting actor were inspected. The preview hook and authority branch used matching visibility checks and separately stored equal offsets. Source review on 2026-12-01. The checks above are adoption criteria for the receiving game.
