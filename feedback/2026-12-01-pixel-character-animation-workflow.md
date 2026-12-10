# Feedback: make pixel-character animation guidance operational

- Date: 2026-12-01
- OneStep version used: 30f5877, current image guidance inspected
- Relevant skills/instructions: skills/vegabond-image/SKILL.md; references/2d-game-characters.md; references/2d-effects-and-motion.md
- Kind: suggestion
- Status: received
- Task context: Research and discussion of stronger pixel-art character generation and walking/attack animation; no implementation or asset production requested yet

## Expected and observed

The user selected game characters and walking/attack animation as the priority. Existing guidance already covers reference roles, logical grids, palette consistency, key poses, fixed origins, world-relative foot contact, loop seams and export inspection. Do not duplicate these as supposedly missing features. The inspected image skill directory contains guidance but no dedicated Python/JavaScript/Lua production helper. The improvement opportunity is more explicit pixel-level authoring decisions and executable preparation, packaging and inspection support. No new generated asset has been measured, so this is a capability proposal, not a demonstrated output defect.

## Evidence and applicability

Actual helper lookups retrieved K-GAME-SPRITE-PRODUCTION, K-GAME-TECH-PIXEL and K-GAME-PROP-BURST-PARTICLE-SPRITES. Adopt their original-cel versus sliced-export comparison, target-size judgment and timing distinctions. The records lookup returned R-CODE-UE-EVIDENCE-PROXY; its independent-oracle lesson supports comparing playback against an authored timeline, but its Unreal incident is not evidence of a sprite-generation failure. A refined sprite/pivot/palette/flicker records query returned no match; absence of all relevant incidents was not proved.

Primary sources checked on 2026-12-01:

- [Saint11 cluster drawing](https://saint11.art/pixel_art_articles/article2/) and [anti-alias/banding](https://saint11.art/pixel_art_articles/article5/): shape clusters and edge rhythm matter; isolated pixels and anti-aliasing can be intentional. Propose warnings and visual inspection rather than universal deletion or prohibition.
- [Aseprite CLI](https://aseprite.org/docs/cli/): sheet and JSON export, tags, padding and extrusion support reproducible delivery. [Pixelorama CLI](https://pixelorama.org/user_manual/cli/): headless sprite-sheet, JSON and layer export provide an alternative adapter. Neither API establishes drawing quality.
- [PixelLab text animation](https://www.pixellab.ai/docs/tools/animate-with-text-new), [skeleton workflow](https://www.pixellab.ai/docs/tools/animate-with-skeleton) and [current API schema](https://api.pixellab.ai/v2/openapi.json): reference-based action animation, pose control and editing are plausible optional backends. The schema distinguishes newer and older engines; do not combine their frame limits into one contract. Provider features were read, not called or independently benchmarked.
- [Sprite Sheet Diffusion](https://arxiv.org/html/2412.03685v2): appearance, pose and sequence modeling address separate conditioning needs; stylized sprite pose estimation remains difficult. Its study does not prove a general native-pixel production solution.
- [Wong and Volino](https://marcovolino.github.io/docs/papers/2025-wong-cvmp.pdf): compares motion/stylization order in a human-portrait pipeline using downsampling-based pixelation. This does not establish deliberate pixel-cluster quality for tiny original game characters.
- [Dead Cells artist's production account](https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-): 3D-to-sprite authoring supports retiming and reuse, while the author explicitly reports flickering-pixel and detail compromises. Conditional option for many directions/equipment, not the first small-scope dependency.

## Suggested improvement

Keep the built-in image generator as the current default. Add a pixel-character guide and small production adapters under the existing image skill, instead of introducing a mandatory external service. Discuss explicit external-service selection before any API integration or paid usage.

1. Establish logical canvas versus displayed size, character height, camera, identity landmarks, role-based palette, outline/alpha policy, pivot, asymmetric equipment and light direction. A generated pixel-looking large image must still be checked on its target grid. Global frame color mapping should preserve intentional lighting effects.
2. Accept one reference pose at native size; define silhouette/pose keys before rendering a full sheet. Walk: contact, down, passing and up poses with world-relative foot movement. Attack: anticipation, active strike, follow-through and recovery, with a consistent hand grip and weapon arc. Keep collision-dependent hit results distinct from authored attack cues. Holds need not use equal durations; avoid requiring an exact duplicate final loop frame.
3. Reuse the identity reference and appropriate neighboring keys when repairing one frame. Separate data normalization from art repair: align a fixed source origin, not every changing bounding-box bottom; palette quantization and downsampling cannot repair an incorrect silhouette, grip or action.
4. Deliver equal-canvas frames or reconstructible trim offsets, sheet PNG, durations, clip/direction names, pivots and event metadata, plus normal-speed and frame-step previews. Editable Aseprite/Pixelorama sources are optional when supported. Automation checks dimensions, palette/alpha violations, clipping, duplicates and duration sums; humans/visual review judge intended holds, cluster quality, identity and action reading.
5. Compare current and strengthened workflows on the same reference for idle/walk/attack, then on a new body type or resolution. Include asymmetric weapons and intentional holds. Measure accepted-clip rate, visible failures, number of local repairs, retries and total time/cost to a usable asset. Inspect actual sliced exports at target size and speed; report engine import separately. Test detectors with deliberately shifted origins, wrong durations and palette drift so internally consistent metadata cannot certify bad playback.

## Review and verification

Source-to-claim review completed; implementation, generation quality, service cost and target-engine import remain unverified. No skill/code/store entry was changed and no external generation service was invoked. PATH inspection found FFmpeg but did not resolve Aseprite or Pixelorama; this is not a machine-wide installation inventory. Proposal retained for user discussion and maintainer review; no adoption or production-quality claim.
