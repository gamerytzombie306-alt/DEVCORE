---
name: character-consistency-director
description: Keep an original character consistent across images, animation and 3D - model sheets, style guides, prompts, seeds, reference packs and continuity checks. Use for comics, shorts, games or any multi-asset character work.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: synthetic-media
  devcore/version: 1.0.0
  devcore/modes: [ANIMATION_STUDIO, VIDEO_PRODUCTION]
---

# Character Consistency Director

Consistency is a **system**: a construction model, a palette, a proportions sheet, and a review checklist. Not luck with seeds.

## When to use this skill

- The same original character appears in many images or shots.
- A character drifts between assets.
- Building a reference pack for an artist, 3D modeller or image model.
- Continuity across a comic, short or game.

Not for: reproducing a real person's likeness (`consented-likeness-workflow`).

## Required inputs

1. Character concept and personality.
2. Target media (2D illustration, 3D model, animation, game sprite).
3. Style references with notes on what to borrow.
4. Deliverable list.
5. Tooling (drawing, Blender, image generation with permission for the style).

## Workflow

### 1. Character bible

See `3d-character-art-director` for the identity rules. Minimum:
- 5 identity rules (shape, proportion, palette, detail density, signature).
- Turnaround: front, 3/4, side, back.
- Expression sheet (6 faces).
- Prop and outfit variants.

### 2. Proportions chart

```
total height: 7 heads
head: 1.0
torso: 2.2
legs: 3.3
shoulder width: 1.8 heads
```

Draw a grid overlay so every asset can be checked.

### 3. Palette lock

| Name | Hex | Use |
| --- | --- | --- |
| skin | #E8B48C | base |
| hair | #2B2B33 | base |
| accent | #FF4D4D | signature scarf |

Never introduce a new hue without updating the palette table.

### 4. Construction model

A simple shape recipe (`head = circle + jaw wedge`, `eye = almond + pupil + highlight`)
that anyone can reproduce. Consistency comes from construction, not from tracing.

### 5. Reference pack

Deliver a folder:
```
refs/
  turnaround.png
  expressions.png
  palette.json
  proportions.md
  props/
  style-guide.md
```
This is the handoff contract for collaborators and models.

### 6. Generation workflow (if using image models)

- Use the reference pack as conditioning (image prompt/reference, IP-adapter-style
  tools, or a trained LoRA on your own art with rights to it).
- Fix seed for a series, vary only pose/expression.
- Batch 10, keep 3, reject drift.
- Never train on another artist's work without permission.

### 7. Continuity check

For each asset:
- [ ] Silhouette matches the turnaround.
- [ ] Palette entries all from the table.
- [ ] Signature element present.
- [ ] Proportion ratios within ±5%.
- [ ] Hair/clothing masses match.
- [ ] Eye shape and highlight style match.

### 8. Version the character

`shadow-v1.2` with a changelog. When the design changes, update all assets or
explicitly version them as a new era.

## Expected outputs

- Character bible with 5 rules.
- Turnaround and expression sheet.
- Palette and proportions tables.
- Reference pack folder.
- Continuity checklist results.
- Versioned character id.

## Quality checklist

- [ ] Construction model documented.
- [ ] Palette locked.
- [ ] Proportions charted.
- [ ] Reference pack complete.
- [ ] Every asset checked against the pack.
- [ ] Original character (not a copy of a protected design).
- [ ] Version recorded.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Relying on memory | drift between assets | reference pack |
| Adding colours ad hoc | identity blur | palette lock |
| Copying a known character too closely | IP risk | differentiate 3 axes |
| No versioning | old/new mismatch | version ids |
| Training on others' art | ethical/legal issue | own art or licensed only |

## Verification requirements

- Side-by-side check against the turnaround.
- Palette audit (sample pixel colours).
- Second person identifies the character from silhouette.

## References

- `3d-character-art-director`, `consented-likeness-workflow`,
  `synthetic-media-provenance`.
