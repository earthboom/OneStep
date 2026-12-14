---
id: K-CODE-RTR-PRESENT-QUEUE-POLICY
title: "Why can an extra back buffer improve frame cadence or increase latency?"
summary: "Distinguish swapchain image count from queue policy and observe the age of the frame actually displayed."
kind: reference
scope: "Back buffers, display presentation and frame age"
keywords: ["triple buffering latency","swapchain present queue","FIFO mailbox present modes","VSync scanout frame age","트리플 버퍼링 지연","스왑체인 표시 대기열","FIFO 메일박스 표시 모드","수직 동기 스캔아웃 프레임 지연"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-FRAME-PIPELINE-LATENCY, K-CODE-RTR-XR-MOTION-TO-PHOTON]
---

# Why can an extra back buffer improve frame cadence or increase latency?

## Guidance

Keep rendering and scanout buffers separate. Compare FIFO, replacement policies and vertical synchronization with actual rendering and presentation timestamps.

## Applicability and exceptions

Extra images can reduce producer stalls. Queueing completed frames can increase input age. Variable refresh and compositor policy affect when they appear.

## Checks

Record input, GPU completion and scanout or display completion. Compare drops and age, holding refresh and workload constant.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.6.1–23.6.2 · pp. 1011–1013 · Fig. 23.12 · [Vulkan present modes](https://docs.vulkan.org/refpages/latest/refpages/source/VkPresentModeKHR.html)
