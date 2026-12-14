---
id: K-CODE-RTR-OIT
title: "How can intersecting transparent surfaces be composited?"
summary: "Choose per-pixel layer recovery or an approximation by comparing depth complexity, available memory and accepted color error."
kind: reference
scope: "Multiple overlapping translucent fragments with no reliable mesh order"
keywords: ["OIT","order independent transparency","depth peeling","A-buffer","k-buffer","weighted blended OIT","순서 독립 투명도","깊이 박리","다층 알파 혼합","픽셀별 연결 리스트","가중 혼합"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-ALPHA-ORDER]
---

# How can intersecting transparent surfaces be composited?

## Guidance

Depth peeling extracts layers over passes. An A-buffer stores fragments for per-pixel ordering. A k-buffer bounds storage. Weighted blended OIT accumulates weighted colors and remaining background transmission.

## Applicability and exceptions

Exact approaches need enough passes or storage. Weighted colors can misrepresent overlapping nearly opaque surfaces at similar depths. Accurate aggregate alpha alone cannot recover color order.

## Checks

Render crossing colored layers from two views and reverse submission order. Compare to a fully sorted pixel reference, then increase overlap and inspect truncation or memory use.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §5.5.2 · pp. 154–159 · Figs. 5.35–5.38 · Eqs. 5.27–5.28

Source review only. The checks above are proposed exercises.
