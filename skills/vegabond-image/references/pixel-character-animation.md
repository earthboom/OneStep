# Pixel characters and action animation

Use with the [character guide](2d-game-characters.md) and [motion guide](2d-effects-and-motion.md). Keep the built-in image generator as the default. Provider-specific animation services and editor adapters are optional capabilities, not implicit dependencies or permission for paid usage.

## Establish the production contract

Separate the logical drawing grid, exported pixel dimensions and enlarged presentation. A large image that looks pixelated is a visual candidate, not proof of native pixel art. Choose the actual brief's canvas, character height, camera, directions, palette and alpha policy. A 64×64 canvas, 16 visible RGB colors and binary alpha are a useful small pilot, not universal defaults for every game.

Record fixed identity landmarks, palette roles (outline, skin, outfit, metal, accent), light direction, asymmetric equipment and the weapon hand. Set a common origin and foot baseline with room for anticipation, weapon arcs and intentional jumps. Do not center every frame using its changing visible bounding box. Match color roles across frames without erasing intended lighting changes. Judge clusters and silhouette at 1× and integer enlargement; isolated pixels and selective anti-aliasing can be deliberate.

Accept a reference for identity and silhouette separately from accepting its export format. If the reference fails native size, alpha or palette checks, dependent animation can proceed only as an explicitly labeled visual experiment. Establish a working pixel finishing/export capability before promising production-ready frames.

## Choose references and a feasible authoring route

Retrieve project style, accepted character art and relevant motion examples before drawing. Ask separate questions about appearance, action and production problems; a match on "AI" may concern enemy behavior rather than image generation. Refine with sprite/pixel/pose terms when results are unrelated. Read the useful examples and explain which visible features or timing decisions transfer. A reference's proportions, camera, equipment and movement must fit the current brief; do not import arbitrary frame counts or timing numbers from a tutorial as requirements.

Choose the route by revision cost and available capabilities:

| Need | Route to compare | Boundary |
| --- | --- | --- |
| Distinctive hero and freely changing silhouettes | Built-in concept/key generation, then permitted pixel editing and export | Generated candidates still need a native-grid finishing pass |
| Many outfits/NPCs with a shared body | Authored motion template with semantic body labels and material roles | Template fixes much of the silhouette; capes, loose hair and held props need additional motion |
| Quick motion candidates | An explicitly selected reference/pose-conditioned generator | Verify this character and action; provider examples are not local evidence |
| Many directions and equipment combinations | Shared 2D/3D rig, sprite output and pixel cleanup | Check rotation artifacts, occlusion and the intended drawing style |

For a pixel editor route, establish actual read, draw/edit, undo, layer/frame, duration and export operations before claiming it works. A text grid with stable palette symbols can give an agent precise editable pixels, but accuracy of placement does not establish artistic quality. Read/render the edited result and inspect it after each meaningful change. Do not replace a missing editor with a claim that a script or MCP connection exists. Keep the active image-generation/editing rules in force; do not silently install an external service or switch providers.

## Produce and review in passes

Keep one short working brief with source roles, immutable landmarks, target display size, motion beats, available tools and acceptance checks. Preserve the actual prompt, source images and selected output so comparisons can be reproduced.

1. **Reference:** compare a few designs at the intended display size when design is open. Choose readable contour and color groups before small ornament. Freeze a production reference only after its actual native-grid checks pass; otherwise mark it a concept reference.
2. **Blocking:** use flat silhouettes or large flat clusters for a few action extremes. For an attack, compare anticipation, strike and recovery before completing a sheet. For walking, inspect the contact and passing poses plus their opposite-leg counterparts. Detail cannot rescue an unreadable action.
3. **Motion:** play the keys with authored durations, then add only necessary transitions. Preserve deliberate holds and abrupt impact changes. Interpolation is a candidate generator, not an obligation to smooth every transition. Check planted feet under the intended game movement.
4. **Finish:** preserve palette roles, limb volumes, grip and asymmetry. Treat hair/cape lag separately from body motion. Retain accepted regions and frames; a whole-sheet reroll is not the default correction.
5. **Repair:** name a visible defect and its frame/region, propose one change and identify preserved features. Keep the prior candidate. Compare old/new at 1×, enlarged and in motion; retain the change only when the defect improves without violating preservation checks. A score or lower color count cannot decide this alone.

Each pass ends with observed evidence: accepted, rejected or unverified and the reason. These are agent review gates, not repeated requests for user approval. If native-grid finishing is unavailable, finish independent guidance/tools and report the blocked asset stage. Do not multiply full animation generations from the same failed premise.

## Preserve a small prop from the first drawing through motion

Before generating a pose, name the two visible cues that distinguish the prop at play size, its attachment and its clearance from adjacent shapes. For a brass belt key, ask for an open bow and a toothed end hanging clear of the glove. Compare a compact and an elongated silhouette on the same character at 1× when the shape is uncertain. Record the first candidate before cleanup. Carry the accepted shape into the action brief; place it from the belt in each pose and redraw its tilt or occlusion as the torso moves.

For an exact color edit inside an existing opaque silhouette, use `scripts/sprite_patch.py` with Python and Pillow. Extend the native clip manifest shown under **Reusable playback review** with the source PNG's lowercase SHA-256 and a symbol palette sampled from its opaque pixels. Add a patch only to frames needing repair. For example:

```json
{
  "source_sha256": "<hash of the original PNG bytes>",
  "palette": {"g": "#cfad82", "s": "#856021"},
  "frames": [
    {"rect": [0, 0, 64, 72], "label": "Contact", "ms": 120,
     "patch": {"at": [30, 46], "rows": [".gg.", "g..s", ".ss."]}}
  ]
}
```

`at` is measured from the top-left of the frame. Rows define the edit area, one symbol per source pixel. A dot preserves the underlying pixel, including its alpha. To draw a dark hole over clothing, use a sampled clothing color there. Edits into transparency and edits shared by overlapping frame rectangles require a separate authoring pass. The manifest also needs `image`, `canvas`, `pivot` and `loop`. Use whole-millisecond exposures for the PNG preview.

```text
python skills/vegabond-image/scripts/sprite_patch.py repair.json --out-dir revision-01
```

The new directory contains the revised transparent `sheet.png` and a native-size `comparison.png` with the original on the left, the revision on the right, and light and dark backgrounds. Multi-frame comparisons play with the specified exposures. Inspect the exported frames at 1×, compare each attachment with its neighboring poses and keep first-generation results separate from repaired results.

## Author motion before a complete sheet

- Start with a few readable keys. Reuse the identity reference and specify the pose reference's role; keep accepted keys when repairing another frame.
- Idle: decide which parts breathe or lag and which contacts stay fixed. Avoid accidental whole-body jitter.
- Walk: contact, down, passing and up, then the opposite leg. Check the loop transition without requiring a duplicate final frame. In-place preview does not establish foot contact under world movement; compare planted-foot movement with the intended game speed.
- Attack: ready, anticipation, active strike, follow-through and recovery. Check silhouette, continuous weapon grip and arc at every key. Author frame durations explicitly; strike and anticipation need not last equally long. Separate attack cues from collision-confirmed hit effects.
- Treat frame count, drawing count and time as different quantities. Intentional holds and duplicates are valid. Define whether a clip loops, returns to idle or holds its last pose.

Generate complete sheets only after the key sequence is legible. Review adjacent frames and loop boundaries at normal speed, slower speed and frame step. Fix the smallest failed region/pose, comparing the revised result against both the identity source and neighboring keys. If the same prompt approach repeats a failure, reassess the production method instead of silently relaxing the contract.

## Inspect actual pixels and exports

For a uniform PNG sheet, the checkout supplies a read-only helper at `skills/vegabond-image/scripts/sprite_audit.py`. It requires Python and Pillow in that interpreter. If Pillow or the helper is unavailable, report the missing capability; use an available editor's actual pixel inspection or leave mechanical checks unverified. Do not claim a helper ran from a successful import or a prompt alone. Portable/web environments may need the full checkout for executable helpers.

From the checkout root, for a 4-column, 2-row walk sheet:

```text
python skills/vegabond-image/scripts/sprite_audit.py walk.png --columns 4 --rows 2 --cell 64 --max-colors 16 --alpha binary --report walk-audit.json
```

Choose parameters from the accepted brief, not from whatever makes the output pass. Exit 0 means the declared mechanical checks pass, 1 means a contract check failed, and 2 means execution/input failed. The helper never rewrites artwork. It measures actual dimensions, integral cell boundaries, visible RGB palette and alpha values. Alpha greater than zero contributes to the palette, including faint residue. `--alpha any` permits partial transparency only when the brief permits it. A transparent pixel somewhere does not prove the entire background is clean; inspect against light and dark backgrounds.

Cell bounds, empty frames and exact duplicate pairs are review evidence, not automatic animation-quality verdicts. Transparent RGB bytes can differ even when frames look identical. The tool does not certify cluster design, identity, pose, consistent pivots, contact, timing or engine behavior.

Never round fractional cell widths and call the slices exact. Return to an editor or explicit frame rectangles with an inspected layout. Keep original canvases or provide reconstructible trim offsets; preserve intended vertical motion and lunges. Distinguish resizing/palette conversion from drawing repair: conversion cannot fix the wrong silhouette, grip or motion. Follow the active image tool's editing rules when selecting a finishing method.

Inspect final exported frames, not just an attractive full sheet. Deliver PNG frames/sheet, frame rectangles or grid, clip and direction names, durations, loop policy, pivots/trim offsets and authored event cues as needed by the target engine. Include editable source when available. Padding/extrusion and engine filtering are target-specific. Keep editor preview, game import and world-relative movement results separate.

### Reusable playback review

`scripts/sprite_review.py` builds an offline HTML preview with embedded original PNG bytes, authored frame durations, step/scrub, one-shot/loop, previous-pose overlay, silhouette display and a common origin. It requires Python and Pillow. It changes neither the PNG nor the manifest and produces no normalized PNG. Its equal-canvas rectangles must be explicit integers within the source image. Reconstruct trimmed frames before using this viewer; do not invent uniform slices for an irregular sheet.

Write a task-local JSON manifest (image paths are relative to it):

```json
{
  "title": "Attack keys — visual candidate",
  "image": "keys.png",
  "canvas": [64, 64],
  "pivot": [32, 54],
  "loop": false,
  "frames": [
    {"rect": [0, 0, 64, 64], "ms": 180, "label": "anticipation"},
    {"rect": [64, 0, 64, 64], "ms": 60, "label": "strike"},
    {"rect": [128, 0, 64, 64], "ms": 140, "label": "recovery"}
  ]
}
```

The numbers illustrate a manifest, not a mandatory attack recipe. Rectangles address source pixels; canvas and pivot address the review display. Larger equal source canvases are fitted proportionally for diagnostic viewing and visibly marked non-native. No frame is recentered by its changing bounding box.

```text
python skills/vegabond-image/scripts/sprite_review.py clip.json --output review.html
```

Exit 0 means the preview was built, not that the artwork passes. Exit 2 means invalid input or an execution error. Open the HTML, exercise playback and inspect the actual drawings; unit tests or the generated HTML alone do not prove browser rendering. Engine movement, collisions and attack events remain separate checks.

## Verify the improvement

Compare the same reference and action brief before and after a workflow change; then use a different character or resolution. Track accepted clips, specific visible failures, repair attempts and time/cost to a usable result. A detector regression test proves the detector, not artwork quality. Derive expected sequence/duration/contact independently of generated metadata, and verify against actual playback. Report any omitted comparison or engine run as unverified.

Use the same generation/repair budget for a controlled comparison and retain failures, not only the best samples. Compare reference-first/key-first generation and, when available, an editor/template route against the existing baseline. Include asymmetric equipment and secondary motion. Evaluate format compliance, identity, silhouette/cluster craft, action/timing, continuity/contact and editability separately. A still frame or high similarity can conceal absent motion. If only one character, a different number of drawings, or different tools were tested, label the result exploratory; do not claim a general acceptance-rate gain. A second body type should be held out from tuning the first recipe.

The first built-in-generation pilot produced recognizable candidates but failed its 64px/16-color/binary-alpha contract, including after one alpha repair. This is evidence for enforcing export gates, not evidence that prompting alone now produces native sprites or that an optional provider solves these failures.

## Basis

Apply `K-GAME-SPRITE-PRODUCTION` for fixed origins, original/export comparison and timing; `K-GAME-TECH-PIXEL` for deliberate clusters and target-grid review; and `K-GAME-PROP-BURST-PARTICLE-SPRITES` for separating drawing, state and time. The independent-oracle lesson from `R-CODE-UE-EVIDENCE-PROXY` is conditional methodological guidance, not a sprite incident.

Primary references: [Saint11 clusters](https://saint11.art/pixel_art_articles/article2/), [selective anti-aliasing](https://saint11.art/pixel_art_articles/article5/), [Aseprite export](https://aseprite.org/docs/cli/), [Pixelorama export](https://pixelorama.org/user_manual/cli/). Editor documentation establishes export capability, not generated drawing quality.

Further design evidence (read 2026-12-01): [Sprite Sheet Diffusion](https://arxiv.org/html/2412.03685v2) separates reference, pose and temporal conditioning; its limited dataset does not certify production exports. [Directional frame generation](https://arxiv.org/html/2610.27253v1) reports unresolved extreme deformation/occlusion and no full-sequence temporal evaluation. [Aseprite AI Artist](https://github.com/with-pebbly/aseprite-ai-artist) demonstrates the editable grid/readback approach; its documented quality claims are not a local benchmark. [Semantic Sprite Skinning](https://github.com/schlessera/semantic-sprite-skinning) provides template reuse and reports body-shape, secondary-motion and score-versus-taste limitations. [Cartwright's GDC session overview](https://gdcvault.com/play/1020575/Animation-Bootcamp-Fluid-and-Powerful) motivates strong keys and timing under frame constraints. Do not transplant external skill instructions or numeric style rules wholesale.

## Keep a belt prop readable through an arm swing

Pick the feature the player needs to see. On a small key, the open bow and the two teeth distinguish it from a buckle. Watch the walk at native size and normal speed to find which feature disappears and what covers it. If the near hand crosses the bow, keep the key on its belt pin. Hold its size, angle, colors and outline treatment steady while editing the hand path.

Shorten the hand's forward reach gradually across the crossing poses, then ease back into the original path. Reconnect the forearm to the same elbow. Preserve the pose where the hand reverses and its timing against the opposite foot. In the mechanic's eight-pose walk, a shift of up to three native pixels toward the rear kept the bow fully visible for one extra pose. The amount depends on the sprite and the reach of its arm.

Play both cycles in sync at 1×. Check how long the whole bow stays visible and how much survives the worst crossing. Then watch the whole figure through the loop boundary for a stalled wrist, a sharp bend or a shortened swing that changes the gait. Recheck the run and landing separately: a raised running hand can already clear the belt, and a swinging key on impact can draw attention before its shape is clear. If recognition is the goal, ask a fresh viewer to name the object without a cue; visible pixels alone measure clearance.
