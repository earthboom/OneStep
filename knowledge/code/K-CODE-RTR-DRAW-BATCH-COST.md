---
id: K-CODE-RTR-DRAW-BATCH-COST
title: "Why can fewer draw calls increase GPU work?"
summary: "Batch compatible state or instance a shared mesh while keeping the visibility granularity that the scene needs."
kind: reference
scope: "Render state sorting, static mesh consolidation and instancing"
keywords: ["small batch problem","draw submission overhead","static mesh consolidation","instancing cull granularity","작은 배치 문제","드로우 제출 고정비","정적 메시 통합","인스턴싱 컬링 단위"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PIPELINE-BOTTLENECK-TEST, K-CODE-RTR-VERTEX-REUSE]
---

# Why can fewer draw calls increase GPU work?

## Guidance

Group compatible draws and place per-instance attributes in a separate stream or buffer. Merge nearby static objects when it preserves visibility and selection needs.

## Applicability and exceptions

A large aggregate can keep off-screen geometry alive. A shared shader can reduce state changes while adding GPU branching or register pressure. Historical draw budgets depend on hardware and API.

## Checks

Compare original, spatially grouped and instanced draws. Record CPU submission, culled instance counts, pixel coverage and GPU times with the same camera.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §18.4.2 · pp. 793–798 · Figs. 18.2–18.4 (pp. 797, 799–800)
