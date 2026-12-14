---
id: K-CODE-RTR-OCCLUSION-PROXY-QUERY
title: "When does a zero-sample occlusion query safely hide an object?"
summary: "Query a correctly projected conservative proxy against existing occluders, and consume the result without blocking the submission path."
kind: reference
scope: "Hardware occlusion queries using object or hierarchy bounds"
keywords: ["bounding proxy occlusion query","near plane occlusion query","conditional draw predicate","asynchronous occlusion results","경계 프록시 가림 쿼리","근평면 가림 쿼리","조건부 드로우 술어","비동기 가림 결과"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-DELAYED-READBACK, K-CODE-RTR-FRUSTUM-PLANE-MASK]
---

# When does a zero-sample occlusion query safely hide an object?

## Guidance

Disable color and depth writes for proxy queries. Batch suitable nodes and consume available results or use predicated drawing where supported.

## Applicability and exceptions

A near-plane crossing or an eye inside the proxy can invalidate a naive zero result. Visible-heavy scenes can pay query overhead for little gain.

## Checks

Compare with culling disabled while crossing a proxy and while moving an occluder. Record query issues, waits, eliminated draws and wrong rejections.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.7.1 · pp. 844–846

[Mattausch et al., CHC++](https://dcgi.fel.cvut.cz/home/bittner/publications/chc%2B%2B.pdf#page=3).
