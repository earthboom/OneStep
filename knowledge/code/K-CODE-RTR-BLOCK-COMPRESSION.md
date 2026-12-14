---
id: K-CODE-RTR-BLOCK-COMPRESSION
title: "How much GPU payload does a BC texture need?"
summary: "Count whole blocks at each level and select compression by the meaning of the channels."
kind: reference
scope: "BC texture payload estimates excluding allocation padding"
keywords: ["block compression","BC1","BC4","BC5","BC6H","BC7","ASTC","ETC2","YCoCg","텍스처 압축","블록 압축","텍스처 메모리","비트율"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-TEXTURE-UV]
---

# How much GPU payload does a BC texture need?

## Guidance

A 4×4 block uses 8 bytes for BC1 or BC4 and 16 for BC2, BC3, BC5, BC6H or BC7. BC5 can hold normal XY, BC6H targets HDR color and BC7 targets high-quality LDR color.

## Applicability and exceptions

Round each dimension up to whole blocks per level. Account separately for layers, faces and platform alignment. The BC7 storage cell in this PDF conflicts with the text and Microsoft specification.

## Checks

A 1024² BC7 base level contains 256² blocks of 16 bytes, or 1 MiB. Inspect compressed normals by angular error and color ramps for banding.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §6.2.6 · pp. 192–198 · Table 6.1 · Figs. 6.21–6.23 · [Microsoft BC7](https://learn.microsoft.com/en-us/windows/win32/direct3d11/bc7-format)

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
