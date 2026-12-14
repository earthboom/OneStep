---
id: K-CODE-RTR-GPU-MEMORY-PATH
title: "Which memory path limits a GPU buffer transfer?"
summary: "Identify whether the data travels through local VRAM, a host device link, or shared memory, and measure the relevant stage."
kind: reference
scope: "Discrete and unified graphics memory and transfers"
keywords: ["GPU local VRAM bandwidth","PCIe upload staging bandwidth","unified memory architecture GPU","GPU CPU shared cache","GPU 로컬 VRAM 대역폭","PCIe 업로드 스테이징","GPU 통합 메모리 구조","GPU CPU 공유 캐시"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-DELAYED-READBACK, K-CODE-RTR-PIPELINE-BOTTLENECK-TEST]
---

# Which memory path limits a GPU buffer transfer?

## Guidance

Track data residency, update frequency, staging copies and whether transfers overlap useful work. Keep frequently reused data on a suitable path for the target.

## Applicability and exceptions

Shared physical memory can remove some copies and still incur contention or synchronization. A peak interface rate does not determine transfer delay.

## Checks

Compare static and dynamically updated buffers. Record bytes copied, wait events and pass time on discrete and unified hardware if available.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.3–23.4 · pp. 1005–1007 · Fig. 23.9
