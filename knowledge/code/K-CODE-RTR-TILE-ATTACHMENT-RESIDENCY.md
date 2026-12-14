---
id: K-CODE-RTR-TILE-ATTACHMENT-RESIDENCY
title: "When can a tile-based GPU keep render attachments off the external bus?"
summary: "Keep compatible color, depth and intermediates resident in tile memory until their required output or resolve."
kind: reference
scope: "Tile memory, attachment load/store, MSAA resolve and writeback"
keywords: ["tile-based renderer attachment residency","tile memory render pass store","pixel local storage deferred","Mali transaction elimination","타일 기반 렌더러 타깃 상주","타일 메모리 렌더 패스 저장","픽셀 로컬 저장소 디퍼드","말리 트랜잭션 제거"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-GPU-PARALLEL-SORT, K-CODE-RTR-RENDER-TARGET-FAST-CLEAR, K-CODE-RTR-MSAA]
---

# When can a tile-based GPU keep render attachments off the external bus?

## Guidance

Group compatible work and express transient targets, clear, stores and resolves according to their use. Check what stays on-chip rather than assuming all tile passes do.

## Applicability and exceptions

Geometry binning has storage and traffic costs. Framebuffer fetch or tile-local APIs have device limits. Transaction elimination skips unchanged writeback when supported.

## Checks

Compare preserved and discarded attachments and MSAA resolve strategies. Measure external color and depth traffic with equal image quality.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.10.1 · pp. 1024–1029 · Figs. 23.20–23.23 · [Arm tile-based rendering](https://support.arm.com/documentation/102662/0100/)
