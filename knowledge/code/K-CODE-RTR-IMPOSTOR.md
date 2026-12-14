---
id: K-CODE-RTR-IMPOSTOR
title: "When should a captured impostor be replaced or updated?"
summary: "Projected resolution, changing silhouette and animation can exceed what a previous capture represents."
kind: reference
scope: "View-dependent texture captures and overlapping cutout LOD"
keywords: ["impostor refresh","billboard cloud","capture angle LOD","polypostor","임포스터 갱신","빌보드 클라우드","캡처 각도 LOD","폴리포스터"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-BILLBOARD-ORIENTATION]
---

# When should a captured impostor be replaced or updated?

## Guidance

Measure change in screen space and update or switch representations when error is visible. Check angle and scale separately.

## Applicability and exceptions

Multiple planes retain more structure but can overlap heavily. Test overdraw and ordering where cutouts intersect.

## Checks

Orbit and approach the object independently, then animate it at a fixed camera and record the first visible disagreement.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§13.6.4–13.6.5 · pp. 561–564 · Figs. 13.13–13.15
