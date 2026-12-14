---
id: K-CODE-RTR-XR-LATE-LATCH
title: "How can an XR renderer use newer pose data without stalling the GPU?"
summary: "Update pose close to its supported consumption point and pace submission for the compositor's deadline."
kind: reference
scope: "XR late latching, GPU fences and compositor pacing"
keywords: ["late latching XR pose","XR compositor fence","adaptive queue ahead VR","running start frame pacing","XR 레이트 래칭 포즈","XR 컴포지터 펜스","VR 적응형 사전 제출","런닝 스타트 프레임 주기"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-RENDER-LAYERS, K-CODE-RTR-XR-ROTATIONAL-TIMEWARP, K-CODE-RTR-FRAME-PIPELINE-LATENCY]
---

# How can an XR renderer use newer pose data without stalling the GPU?

## Guidance

Latch pose data as late as the runtime and GPU synchronization allow. Use the runtime timing and completion fences to observe work readiness and feed the next frame on schedule.

## Applicability and exceptions

CPU-side culling may have used an older view. Queuing earlier can reduce GPU gaps and increase pose age. Image warping changes the finished image, while late latching supplies newer data for a consuming stage.

## Checks

Trace pose time, GPU completion, compositor selection and displayed-frame misses while varying queue depth or load. Verify that late motion preserves culling coverage.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.4.2 · pp. 938–939 · Fig. 21.13
