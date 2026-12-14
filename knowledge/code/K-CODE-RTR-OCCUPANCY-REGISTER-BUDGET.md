---
id: K-CODE-RTR-OCCUPANCY-REGISTER-BUDGET
title: "How do register limits change the number of resident waves?"
summary: "Round residency down to whole groups allowed by each resource, and use occupancy together with ready waves and latency stalls."
kind: reference
scope: "Register-limited occupancy and instruction-level parallelism"
keywords: ["occupancy register budget","whole resident warp count","VGPR allocation granularity","occupancy ILP register spilling","점유율 레지스터 예산","정수 상주 워프 수","VGPR 할당 단위","점유율 명령 병렬성 스필"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-WAVES, K-CODE-RTR-COMPUTE]
---

# How do register limits change the number of resident waves?

## Guidance

Start from register capacity, per-lane demand and wave width. Apply whole-wave counts, allocation granularity, workgroup and other device limits.

## Applicability and exceptions

A greater resident count can improve latency hiding. Extra registers can enable independent instructions, while register spill and cache contention can change the bottleneck.

## Checks

Given the study model, verify 32 and 13 resident warps at 27 and 150 registers. Compare register allocation, spill, waits and time on the target GPU.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §23.2–23.3 · pp. 1002–1006 · Fig. 23.8 · Eqs. 23.12–23.13 · [AMD occupancy guide](https://gpuopen.com/learn/occupancy-explained/) · [CPU check](../sources.md#src-rtr4-study-evidence)
