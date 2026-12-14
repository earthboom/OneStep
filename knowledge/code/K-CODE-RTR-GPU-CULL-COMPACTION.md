---
id: K-CODE-RTR-GPU-CULL-COMPACTION
title: "How does a GPU culling pass submit only survivors?"
summary: "Compact surviving items on the GPU and write the count or arguments used by an indirect draw."
kind: reference
scope: "Object, cluster and primitive culling without a CPU readback from the draw list"
keywords: ["GPU culling compaction","indirect draw arguments","instance cluster triangle culling","visible draw list","GPU 컬링 목록 압축","간접 드로우 인자","인스턴스 클러스터 삼각형 컬링","가시 드로우 목록"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-HIZ-FARTHEST-DEPTH, K-CODE-RTR-COMPUTE]
---

# How does a GPU culling pass submit only survivors?

## Guidance

Start with inexpensive coarse tests and only add finer tests whose expected saving justifies them. Compact within a bounded output list and order indirect consumers after writes.

## Applicability and exceptions

A variable output of zero, a nearly full list and a capacity limit all need handling. Preserve required material and transparency ordering. Verify clip-space rejection before division.

## Checks

Compare output counts and visible rendering to a CPU reference. Time culling, compaction and indirect drawing separately and together.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.8 · pp. 850–852 · Figs. 19.24–19.25
