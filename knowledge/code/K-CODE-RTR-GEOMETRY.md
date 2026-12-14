---
id: K-CODE-RTR-GEOMETRY
title: "How can a shader change primitives or keep their results for another pass?"
summary: "A geometry shader can emit or suppress geometry. Stream output stores processed primitive data for reuse."
kind: reference
scope: "Optional geometry processing and stream capture in the chapter’s graphics pipeline"
keywords: ["geometry shader","primitive adjacency","stream output","transform feedback","지오메트리 셰이더","인접 정점","스트림 출력","변환 피드백"]
status: active
checked_at: "2026-12-11"
---

# How can a shader change primitives or keep their results for another pass?

## Guidance

A geometry shader receives one primitive per invocation. Primitive adjacency can supply neighboring vertices. The shader can emit nothing or generate output such as a camera-facing quad from a point. Stream output can save processed data, including vertex shader results without a geometry shader. The analogous OpenGL feature is transform feedback.

## Applicability and exceptions

Variable output size and ordering requirements can make large amplification costly. Capturing triangles can repeat vertex data shared by the original indexed mesh.

## Checks

Trace the input topology, emitted primitive count and output buffer size. When only transformed vertex data are needed, compare with a point stream.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§3.7–3.7.1 · pp. 47–49 · Figs. 3.12–3.13

Source review only. The checks above are proposed exercises.
