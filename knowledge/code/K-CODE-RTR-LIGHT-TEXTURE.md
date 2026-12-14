---
id: K-CODE-RTR-LIGHT-TEXTURE
title: "Which coordinates should drive a patterned light?"
summary: "Use a projected image for a frustum, a cube map for a direction, a volume for position or a curve for distance."
kind: reference
scope: "Light modulation using texture coordinates derived from a receiver"
keywords: ["projective texturing","cookie light","gobo","cube map","volume texture","lookup table","투영 텍스처","쿠키 조명","고보","큐브 맵","볼륨 텍스처","룩업 테이블"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-LIGHT-FALLOFF]
---

# Which coordinates should drive a patterned light?

## Guidance

Transform the receiving point into the projector frame and reject points outside its frustum. Modulate that light contribution with the sampled cookie. A cube face follows the signed component of greatest magnitude.

## Applicability and exceptions

A patterned light does not test for intervening blockers. A volume texture reads a position and consumes storage in three dimensions. A cube map reads a direction independent of magnitude.

## Checks

Move the receiver through a fixed projection and check the frustum boundary. A direction of (−3.2,5.1,−8.4) and twice that vector both select the negative Z face.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§6.1.1, 6.2.3–6.2.4, 6.9 · pp. 173, 189–190, 221–222 · Fig. 6.43

Source review only. The checks above are proposed exercises.
