---
id: K-CODE-RTR-SHADOW-BIAS
title: "Why do spots disappear as a contact shadow detaches?"
summary: "Balance depth tolerance against lost contact, then recheck the slope and filter radius."
kind: reference
scope: "Light depth increasing away from the light, with bias subtracted at the receiver"
keywords: ["shadow acne","Peter Panning","slope scale bias","normal offset bias","receiver plane depth bias","contact gap","섀도 애크니","피터 패닝","그림자 바이어스","법선 오프셋","접촉 그림자 분리","그림자가 뜬다"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-SHADOW-MAP]
---

# Why do spots disappear as a contact shadow detaches?

## Guidance

Start with one tap. Use a small constant for precision and a bounded slope term for depth variation. Recheck neighboring taps after widening the filter.

## Applicability and exceptions

Normal offset also changes UV. A local plane can fail in a concavity. Backface depths can leak near thin surfaces or contacts.

## Checks

With stored depth 5, subtracting 0.005 lights 5.002 and blocks 5.020. Subtracting 0.030 incorrectly lights both.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§7.4–7.5 · pp. 236–239, 249–250 · Figs. 7.12–7.14, 7.24

The numerical example was checked on the CPU. See the [chapter notes](../sources.md#src-rtr4-study-evidence). Scene comparisons are proposed exercises. No GPU measurements were made.
