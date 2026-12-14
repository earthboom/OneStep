---
id: K-CODE-RTR-FRACTIONAL-TESS
title: "How can fractional tessellation preserve matching edge samples?"
summary: "Use a symmetric edge pattern, the same partition policy, and identical evaluation along the common boundary."
kind: reference
scope: "Fractional tessellation at shared patch edges"
keywords: ["fractional tessellation factors","symmetric edge partition","edge orientation tessellation","partitioning mode seam","분수 테셀레이션 계수","대칭 변 분할","변 순회 방향 분할","파티션 모드 이음새"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-PATCHES, K-CODE-RTR-EDGE-STITCHING]
---

# How can fractional tessellation preserve matching edge samples?

## Guidance

Select common edge factors from the same data. Use a partitioning mode invariant to edge reversal and evaluate a canonical boundary or reverse the parameter consistently.

## Applicability and exceptions

Matching the factor alone does not align outputs with different partitioning, displacement or math order. Check the actual partition modes of the target API and topology.

## Checks

Reverse the orientation of one neighboring patch. Trace its generated edge parameters and compare both final world positions with displacement enabled.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §17.6.1–17.6.2 · pp. 768–771 · Figs. 17.54–17.59
