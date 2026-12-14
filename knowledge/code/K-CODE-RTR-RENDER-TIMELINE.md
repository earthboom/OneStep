---
id: K-CODE-RTR-RENDER-TIMELINE
title: "Which capture can explain why a rendered frame is late?"
summary: "Use a live timing trace for CPU activity, queue overlap and waits; use state replay to inspect draws and resources."
kind: reference
scope: "Render profiling across application, graphics, compute and display scheduling"
keywords: ["CPU GPU timing trace","PIX Timing Capture","GPU replay timing","render pass markers","CPU GPU 실행 추적","PIX 타이밍 캡처","GPU 재생 타이밍","렌더 패스 마커"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PIPELINE]
---

# Which capture can explain why a rendered frame is late?

## Guidance

Mark CPU work and render passes and align frames across the queue tracks. Inspect submit-to-execute gaps and fence or presentation waits.

## Applicability and exceptions

GPU capture replay can alter the overlap and contention between queues. A blocked CPU call exposes wait time; inspect the timeline to locate its upstream cause.

## Checks

Take one live timing capture and a frame state capture on the same scene. Find the relevant pass in both, then compare overlap only in the timing trace.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.1 and §18.3 · pp. 784–785, 789–790

[Microsoft PIX Timing Captures](https://learn.microsoft.com/en-us/windows/pix/timing-captures/timing-captures-overview).

[Microsoft PIX GPU Capture timing](https://learn.microsoft.com/en-us/windows/pix/gpu-captures/collect-timing-data).
