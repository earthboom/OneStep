---
id: K-CODE-RTR-WRITE-ORDER
title: "Does a shared shader write need atomicity or a specific order?"
summary: "An atomic addition preserves concurrent increments. Order-sensitive compositing also needs a defined access sequence."
kind: reference
scope: "Shared shader resources and Direct3D rasterizer-ordered views"
keywords: ["UAV","unordered access view","data race","atomic operation","InterlockedAdd","ROV","rasterizer-ordered view","경쟁 상태","원자 연산","래스터화 순서"]
status: active
checked_at: "2026-12-11"
---

# Does a shared shader write need atomicity or a specific order?

## Guidance

An unordered access view (UAV) allows addressed writes. A data race can lose increments if two invocations read the same old count before writing. An atomic operation such as InterlockedAdd protects that update.

## Applicability and exceptions

Atomic addition alone provides no general memory barrier or draw ordering. A rasterizer-ordered view (ROV) orders accesses by overlapping pixel shader invocations within the same draw at the same pixel, including the sample index for sample-frequency execution.

## Checks

First ask whether swapping contributions changes the result. Check totals for counters, and check both submission orders for overlapping translucent colors. Verify ROV overlap conditions separately.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§3.8–3.9 · pp. 51–53 · [InterlockedAdd](https://learn.microsoft.com/en-us/windows/win32/direct3dhlsl/interlockedadd) · [Rasterizer-ordered views](https://learn.microsoft.com/en-us/windows/win32/direct3d12/rasterizer-order-views)

Source review only. The checks above are proposed exercises.
