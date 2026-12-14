---
id: K-CODE-RTR-TEXTURE-TRANSCODE
title: "Why choose storage and sampling formats separately for streamed textures?"
summary: "Transcode compact stored data into a texture format the target GPU can sample efficiently."
kind: reference
scope: "Texture delivery, transcode queues and block-compressed GPU resources"
keywords: ["texture transcoding","Basis Universal KTX2","GPU texture format transcode","texture decoding upload budget","텍스처 트랜스코딩","Basis Universal KTX2","GPU 텍스처 포맷 변환","텍스처 디코딩 업로드 예산"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VIRTUAL-TEXTURE-RESIDENCY, K-CODE-RTR-BLOCK-COMPRESSION]
---

# Why choose storage and sampling formats separately for streamed textures?

## Guidance

Choose a compact container and coding, then transcode into a GPU-supported format as required. Budget read, decode, upload and map as one delivery sequence.

## Applicability and exceptions

Disk compression ratio alone does not predict quality or frame time. Evaluate formats based on channel semantics, device support and latency.

## Checks

Compare file bytes, decoded block format size, peak working allocation, delivery delay and color/normal fidelity on representative tiles.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.10.2 · pp. 870–871 · Figs. 19.41–19.42

[Khronos KTX 2.0 specification](https://registry.khronos.org/KTX/specs/2.0/ktxspec.v2.html).
