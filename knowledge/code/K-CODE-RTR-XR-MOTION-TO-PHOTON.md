---
id: K-CODE-RTR-XR-MOTION-TO-PHOTON
title: "Why does a 90 Hz display still need motion-to-photon measurement?"
summary: "Refresh period sets presentation cadence. Motion-to-photon measures delay from physical movement to corresponding light."
kind: reference
scope: "XR latency, scanout and display deadline diagnostics"
keywords: ["motion-to-photon latency","XR display frame deadline","rolling display scanout","pose sampling delay","움직임 표시 지연","XR 표시 프레임 마감","롤링 디스플레이 스캔아웃","포즈 샘플링 지연"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-FRAME-PIPELINE-LATENCY, K-CODE-RTR-FRAME-TIME-AGGREGATION]
---

# Why does a 90 Hz display still need motion-to-photon measurement?

## Guidance

Track sensor, CPU, GPU, queue, compositor and panel timing. Check the pose evaluated for each presentation time. Rolling displays expose different rows at different times.

## Applicability and exceptions

GPU duration covers only one stage. Prediction and a late pose can improve alignment while simulation and visibility still reflect earlier state.

## Checks

Compare frame intervals, deadline misses, and synchronized measurement of physical motion and visible response. Record scan direction when it matters.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.2.1–21.2.2 · pp. 920–922 · §21.4.2, pp. 938–939 · Fig. 21.13
