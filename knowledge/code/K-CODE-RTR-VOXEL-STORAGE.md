---
id: K-CODE-RTR-VOXEL-STORAGE
title: "Why does doubling voxel resolution multiply dense storage by eight?"
summary: "The sample count grows on all three axes. Sparse structures exploit empty, homogeneous or repeated regions."
kind: reference
scope: "Regular voxel grids and sparse hierarchy storage"
keywords: ["dense voxel grid","SVO storage","sparse voxel DAG","voxel grid memory","밀집 복셀 격자","SVO 저장","희소 복셀 DAG","복셀 격자 메모리"]
status: active
checked_at: "2026-12-12"
---

# Why does doubling voxel resolution multiply dense storage by eight?

## Guidance

Estimate dense memory using sample count times bytes per sample. Subdivide only necessary regions or share identical occupancy subtrees.

## Applicability and exceptions

Node traversal, rebuilds and attributes affect the benefit. Sharing a node requires a clear update policy.

## Checks

At four bytes per sample, 64 cubed uses 1 MiB and 128 cubed uses 8 MiB before structure overhead.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§13.10.1–13.10.2, 13.10.5 · pp. 578–580, 586–587 · Figs. 13.27–13.29

[Chapter 13 CPU example](../sources.md#src-rtr4-study-evidence).
