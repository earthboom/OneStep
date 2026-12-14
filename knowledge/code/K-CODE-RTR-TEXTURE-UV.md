---
id: K-CODE-RTR-TEXTURE-UV
title: "Why does a texture slide, stretch or mirror on a moving mesh?"
summary: "Choose the coordinate frame, projection and address mode before changing the source image."
kind: reference
scope: "Surface mapping and animated texture lookup coordinates"
keywords: ["UV mapping","texel","texture coordinates","UV unwrapping","addressing mode","repeat","mirror","clamp to edge","UV scrolling","UV 펼치기","텍셀","주소 지정 모드","텍스처 애니메이션","UV 스크롤"]
status: active
checked_at: "2026-12-11"
relations:
  requires: [K-CODE-RTR-COVERAGE]
---

# Why does a texture slide, stretch or mirror on a moving mesh?

## Guidance

Mesh UVs can follow a moving object. A world or light projection can stay fixed as the object moves. Repeat takes the fractional coordinate, mirror reverses alternate tiles, clamp extends the edge and border supplies a separate color.

## Applicability and exceptions

Moving a lookup moves a visible feature in the opposite direction. Check the V orientation and any image flip. Projection seams and stretching depend on the unwrap.

## Checks

Use a labeled checker and move the model alone. At u = 1.25, repeat samples 0.25 and mirror samples 0.75. With lookup v − 0.1, a feature at 0.3 appears at 0.4.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §§6.1, 6.4 · pp. 169–176, 200 · Figs. 6.2–6.7

Source review only. The checks above are proposed exercises.
