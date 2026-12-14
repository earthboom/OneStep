---
id: K-CODE-RTR-FUR-SHELLS
title: "Why do layered fur shells break into dots at the silhouette?"
summary: "At a grazing view, the separation between discrete shell slices becomes visible."
kind: reference
scope: "Layered texture rendering for short fur"
keywords: ["fur shells and fins","fur silhouette breakup","shell texture layers","털 셸과 핀","털 실루엣 끊김","털 셸 텍스처"]
status: active
checked_at: "2026-12-12"
---

# Why do layered fur shells break into dots at the silhouette?

## Guidance

Add fin geometry at silhouette edges or switch to an appropriate strand representation. Budget the overdraw of shells separately.

## Applicability and exceptions

Material scattering inside an animal fiber may need medulla interaction beyond cutout geometry.

## Checks

Orbit the model and inspect front-facing and silhouette pixels with shells alone and with fins.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §14.7.3 · pp. 646–648 · Fig. 14.52
