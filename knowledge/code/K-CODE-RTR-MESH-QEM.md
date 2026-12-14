---
id: K-CODE-RTR-MESH-QEM
title: "How does quadric error guide a legal edge collapse?"
summary: "Rank candidate placements by squared distance to incident planes and filter invalid edits first."
kind: reference
scope: "Offline geometric mesh simplification and appearance constraints"
keywords: ["quadric error metric","mesh edge collapse","mesh decimation constraints","vertex clustering simplification","이차 오차 척도","메시 변 축약","메시 단순화 제약","정점 군집화 단순화"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-WATERTIGHT-MESH]
---

# How does quadric error guide a legal edge collapse?

## Guidance

Accumulate plane quadrics for the candidate vertices and evaluate a retained endpoint, midpoint or solved position. Preserve required boundaries, creases and UV charts.

## Applicability and exceptions

A low geometric score can erase appearance cues or produce a fold. Reject invalid topology, degeneracy and flips, and compare silhouette and UV error.

## Checks

In the cube example, moving an edge midpoint to a corner costs 0 by the incident-plane metric, and moving the corner to the midpoint costs 1.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §16.5.1 · pp. 706–712 · Figs. 16.17–16.22

[Chapter 16 CPU example](../sources.md#src-rtr4-study-evidence).

[Garland and Heckbert, Quadric Error Metrics](https://mgarland.org/research/quadrics.html).
