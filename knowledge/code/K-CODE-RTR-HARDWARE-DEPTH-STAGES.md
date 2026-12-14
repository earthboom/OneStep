---
id: K-CODE-RTR-HARDWARE-DEPTH-STAGES
title: "What work do coarse Hi-Z and per-sample early depth each avoid?"
summary: "Use conservative depth ranges to reject tiles and early per-sample tests to reject eligible hidden fragment shading."
kind: reference
scope: "Hardware coarse depth, Early-Z and depth writes"
keywords: ["coarse HiZ vs early depth","zmax and zmin culling","conservative depth shader output","tile depth feedback","거친 HiZ 샘플 얼리 Z","깊이 최대 최소 컬링","셰이더 보수 깊이 출력","타일 깊이 피드백"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-EARLY-Z, K-CODE-RTR-HIZ-FARTHEST-DEPTH]
---

# What work do coarse Hi-Z and per-sample early depth each avoid?

## Guidance

For ordinary LESS depth, reject a tile when the nearest possible triangle depth is beyond all saved depths. Verify the exact compare rule and which shader results affect the fine depth test.

## Applicability and exceptions

Reverse Z, equality, shader depth changes and side effects alter safe rejection. Passing conservative coarse depth leaves work for per-sample tests.

## Checks

Compare front-to-back with opposite draw order, then vary custom depth or discard. Observe coarse rejects separately from shader invocations and late writes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.7 · pp. 1014–1016 · Fig. 23.13
