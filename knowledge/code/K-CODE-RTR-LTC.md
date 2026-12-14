---
id: K-CODE-RTR-LTC
title: "What does an LTC transform when shading a rectangular emitter?"
summary: "Fit a transformed cosine to the response and apply the inverse transform to the source polygon."
kind: reference
scope: "Unoccluded polygonal area lighting using fitted cosine distributions"
keywords: ["LTC","linearly transformed cosines","polygon light","rectangle light","tube light","선형 변환 코사인","다각형 광원","사각형 광원","튜브 광원","면광원 적분"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-BRDF]
---

# What does an LTC transform when shading a rectangular emitter?

## Guidance

Select the fit for the view and roughness, transform the vertices into cosine space, clip to the valid hemisphere, integrate along the edges and apply the fitted magnitude.

## Applicability and exceptions

The variable change preserves the integral of the fitted distribution. Fit error, textured emission and external blockers require separate treatment.

## Checks

Compare to dense integration while varying tilt, roughness and proximity to the horizon. Add a blocker in a separate run.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §10.1.2 · pp. 386–391 · Figs. 10.11–10.15 · Eqs. 10.12–10.13

Source review only. The checks above are proposed exercises.
