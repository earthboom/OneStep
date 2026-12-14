---
id: K-CODE-RTR-WATERTIGHT-MESH
title: "How can a mesh be locally oriented and checked for closure?"
summary: "Orient neighbors across shared edges, then check the topology and sign of closed components."
kind: reference
scope: "Mesh winding, solidity and adjacency validation"
keywords: ["watertight mesh","signed volume winding","nonmanifold vertex fan","mesh face orientation","닫힌 메시 검사","부호 있는 체적 winding","비다양체 정점 부채","메시 면 방향"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-VERTEX-WELD, K-CODE-RTR-NORMAL-MATRIX]
---

# How can a mesh be locally oriented and checked for closure?

## Guidance

Map each undirected edge to its incident faces while keeping each face's original traversal. Neighboring oriented faces traverse the shared edge in opposite directions. For a closed oriented shell, its signed volume can test orientation.

## Applicability and exceptions

Two faces per edge is a first check. Inspect vertex fans, orientability and self-intersections for solid inputs. Inspect shell nesting and intended inside-facing surfaces before global flips.

## Checks

Flip one triangle in a closed test mesh and verify propagation restores shared-edge winding. Two shells joined at only one vertex fail the one-fan test.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.3.2–16.3.3 · pp. 691–694 · Fig. 16.10
