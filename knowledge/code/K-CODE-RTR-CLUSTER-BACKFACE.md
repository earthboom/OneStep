---
id: K-CODE-RTR-CLUSTER-BACKFACE
title: "When does a normal cone let you cull a triangle cluster?"
summary: "Cull only when the entire normal cone remains back-facing across the cluster's position bound."
kind: reference
scope: "Conservative backface rejection for geometry clusters"
keywords: ["normal cone culling","cluster backface culling","cone angle sphere radius","backface cone quantization","노멀 콘 컬링","클러스터 뒷면 컬링","콘 반각 경계 구","뒷면 콘 양자화"]
status: active
checked_at: "2026-12-12"
relations:
  requires: [K-CODE-RTR-NORMAL-MATRIX]
---

# When does a normal cone let you cull a triangle cluster?

## Guidance

Take v as the unit vector from eye to cluster center. Use n dot v > sin(alpha + beta), with beta = asin(radius / distance) for an exterior view and a usable cone.

## Applicability and exceptions

Keep the cluster if the eye is in the bound or alpha + beta reaches 90 degrees. Mirrored orientation, two-sided materials and shutter motion need handling.

## Checks

At alpha 25 degrees and radius/distance 0.2, threshold is about 0.5953. Eye directions at 120, 135 and 180 degrees from the normal axis give keep, reject, reject.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §19.3 · pp. 831–835 · Figs. 19.10–19.13 · Eqs. 19.2–19.3

[Chapter 19 CPU example](../sources.md#src-rtr4-study-evidence).

[Author corrigenda p. 834](https://www.realtimerendering.com/corrigenda.html).
