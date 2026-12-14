---
id: K-CODE-RTR-INDEXED-MESH
title: "What changes among indexed lists, strips and separate vertex streams?"
summary: "Separate triangle connectivity, vertex records and the memory layout of attributes."
kind: reference
scope: "Conventional indexed draws and vertex buffer layout"
keywords: ["indexed triangle list","triangle strip winding","triangle fan topology","interleaved vertex stride","인덱스 삼각형 리스트","삼각형 스트립 winding","삼각형 팬 토폴로지","인터리브 정점 스트라이드"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VERTEX-WELD]
---

# What changes among indexed lists, strips and separate vertex streams?

## Guidance

An indexed list stores three references per triangle and can share records globally within a draw. Fans reuse a pivot, while strips reuse the last two entries and alternate winding. Choose interleaved or separate streams according to what a pass reads and updates.

## Applicability and exceptions

The F=2V−4 relation applies to connected closed genus-zero triangulated topology. Hard normals, UV seams and open boundaries alter render counts. Check index range and restart reservation per draw.

## Checks

Draw a quad as a fan, strip and indexed list, then compare coverage and winding. Measure bytes per attribute stream and actual stride.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.4.1–16.4.3, §16.4.5 · pp. 696–705 · Figs. 16.13–16.15 · Eqs. 16.2–16.8
