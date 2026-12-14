---
id: K-CODE-RTR-AR-COMPOSITING
title: "When can an AR display cover a bright real object with a dark virtual one?"
summary: "Video passthrough can replace camera pixels. Additive optical see-through needs light attenuation to darken direct real light."
kind: reference
scope: "Video passthrough, additive optical display and real-world occlusion"
keywords: ["optical see-through additive","video passthrough compositing","AR real world occlusion","AR lighting estimation","광학 투과형 가산 합성","비디오 패스스루 영상 합성","증강 현실 실물 가림","AR 환경 조명 추정"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-XR-TRACKING-REGISTRATION, K-CODE-RTR-VISIBILITY]
---

# When can an AR display cover a bright real object with a dark virtual one?

## Guidance

For video, align camera image, pose and real depth before compositing. For optical see-through, account for direct light and available attenuation. Use measured or estimated illumination when lighting virtual objects.

## Applicability and exceptions

Video background carries capture-to-display delay. Depth and lighting estimation introduce their own errors; an additive display has a different black level in a bright environment.

## Checks

Move a virtual object behind and in front of a real desk. Test a dark virtual patch and its contact shadow in several lighting conditions.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §21.1 · pp. 917–919 · Fig. 21.2 · §21.4, p. 935
