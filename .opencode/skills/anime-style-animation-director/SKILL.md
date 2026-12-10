---
name: anime-style-animation-director
description: Direct non-explicit anime-inspired 2D/3D animation - character appeal, expression sheets, timing, smears, impact frames, line and colour style - for shorts, game VFX or stylised cinematics. Use for anime-style motion without explicit content.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [ANIMATION_STUDIO, VIDEO_PRODUCTION]
---

# Anime-Style Animation Director

Anime style is **economy of motion**: hold the important pose, cheat the in-between, exaggerate at impact. This skill covers general-audience, non-explicit stylised animation only.

## When to use this skill

- A stylised short, game cutscene or VFX with an anime look.
- Designing expressive characters and expression sheets.
- Timing and impact for action beats.
- Choosing 2D vs 3D vs hybrid.

Not for: sexually explicit content, or any real-person likeness without consent.

## Required inputs

1. Story beat or sequence.
2. Character design and expression sheet.
3. Style references (era, line weight, palette) with notes.
4. Pipeline: 2D (Krita/OpenToonz/CSP), 3D (Blender), hybrid (3D base + 2D overpaint).
5. Delivery format and fps (12-24 for stylised motion, shot at 24).

## Style system

| Element | Choice | Example |
| --- | --- | --- |
| Line | weight, colour | 3px warm-dark brown |
| Eyes | shape, highlight | large, one hard highlight |
| Hair | ribbon vs strand | ribbon masses with 2-3 spikes |
| Shading | cel, 2-tone | hard shadow + rim light |
| Colour | saturated, limited | 5 hues per character |
| Timing | on 2s/3s | action on 1s |

## Workflow

### 1. Expression sheet

Draw the 6 core expressions: neutral, joy, anger, fear, sadness, surprise. Plus
blinks and a "determined" face for action. Consistency comes from a construction
model (circle + cross), not from tracing.

### 2. Layout and key poses

- One key pose per story beat, readable as a silhouette.
- Draw the line of action first.
- Anticipation before action, overshoot after.

### 3. Timing

```
pose A --(3-5 frames hold)--> breaking pose --(1-2 frames)--> impact pose
impact --(2 frames hold)--> smear --(3 frames)--> settle
```

- On 2s for calm conversation, on 1s for action.
- Hold the impact frame 2-3 frames to register.
- Smears and multiples for fast motion.

### 4. Animation principles, anime-flavoured

- Anticipation exaggerated by 1 pose.
- Smear frames (stretched shape with 2-3 limbs).
- Impact frames (white/negative flash, high contrast).
- Hair and cloth lead the body by 1-2 frames.
- Eye darts before head turns.

### 5. 3D assistance (Blender)

Use a 3D blockout for perspective and camera, then overpaint:
- Block characters with primitives, render a clean line pass.
- Use Freestyle or a toon shader for line, then paint.
- Camera moves in 3D are far easier than drawing perspective.

### 6. Compositing

```
line layer + flat colour + shadow layer + highlight + FX (dust, speed lines) + background
```
- Off-white paper background or painted BG.
- Add a subtle paper grain.
- Speed lines on action, not everywhere.

### 7. Sound

Anime sound design is punchy and stylised: sharp whooshes, metallic impacts,
cartoon-ish footsteps, silence before a hit.

### 8. QA

- Flip through the sequence (mirror it) to spot inconsistencies.
- Check silhouette readability.
- Check frame counts and loop points.
- Check colour consistency across shots.

## Expected outputs

- Expression sheet and character model.
- Key poses and timing chart.
- Animated sequence (2D, 3D or hybrid).
- Compositing layers.
- Sound pass.
- QA notes.

## Quality checklist

- [ ] Silhouette readable per key pose.
- [ ] Timing chart followed.
- [ ] Impact frames held.
- [ ] Line/colour consistent.
- [ ] Hair/cloth lead the body.
- [ ] Non-explicit, original characters.
- [ ] Loops clean.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Tracing instead of constructing | wobbly inconsistency | construction model |
| All frames equal detail | no impact | key vs in-between |
| No holds | mushy timing | hold 2-3 frames |
| Overdetailing | unreadable at size | 3-mass read |
| Style drift | characters change | palette + line spec |

## Verification requirements

- Mirrored flip check.
- Silhouette test.
- Loop test.
- Confirm content is non-explicit and characters are original.

## References

- `3d-character-art-director`, `animation-pipeline-engineer`,
  `motion-graphics-designer`, `vfx-particle-director`.
