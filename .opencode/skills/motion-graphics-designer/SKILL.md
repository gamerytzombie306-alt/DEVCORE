---
name: motion-graphics-designer
description: Design 2D motion graphics - kinetic typography, logo reveals, lower thirds, explainer scenes, transitions and data animation - with timing, easing and style systems. Use for title sequences, social graphics, UI animation or video overlays.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: video
  devcore/version: 1.0.0
  devcore/modes: [VIDEO_PRODUCTION, ANIMATION_STUDIO]
---

# Motion Graphics Designer

Motion graphics is **typography and layout with timing**. The design must work as a still frame first.

## When to use this skill

- Logo reveals, title cards, lower thirds.
- Explainer diagrams and data animations.
- Social media graphics and transitions.
- UI micro-animation for games/apps.
- Building a reusable style system.

## Required inputs

1. Brand: logo, fonts, palette, tone.
2. Message and hierarchy per scene.
3. Format: 16:9, 9:16, 1:1, loop.
4. Duration and music/beats.
5. Tool: Remotion, After Effects, Blender, Manim, Rive, CSS.

## Principles

- **One idea per scene.** If a viewer cannot read it in 2 seconds, split it.
- **Hierarchy**: size, contrast, position, motion. One element moves at a time.
- **Easing is meaning**: ease-out for entrances, ease-in for exits, spring for playful.
- **Hold frames**: text needs 1.5s minimum, complex diagrams 3s+.
- **Continuity**: transform elements between scenes (match cuts) instead of cutting everything.

## Workflow

### 1. Storyboard

```
Scene 1: logo draws in, 0-2s
Scene 2: three words kinetic type, 2-5s
Scene 3: data bar chart, 5-9s
Scene 4: CTA + logo, 9-12s
```

Sketches are faster than animating the wrong idea.

### 2. Build the style system

```yaml
colors: {bg: "#0b0f14", fg: "#e6edf3", accent: "#ff4d4d"}
type: {display: "Space Grotesk 800", body: "Inter 500"}
motion: {enter: easeOutCubic 0.4s, exit: easeInCubic 0.25s, stagger: 0.06s}
grid: 12 columns, 8px baseline
```

Tokens make 20 assets consistent.

### 3. Design key frames

Lay out every scene's hero frame as a still. Check at thumbnail size.

### 4. Animate with intent

| Action | Easing | Duration |
| --- | --- | --- |
| Entrance | ease-out / spring | 0.3-0.5s |
| Exit | ease-in | 0.2-0.3s |
| Emphasis | overshoot | 0.4s |
| Transition | custom | 0.3-0.6s |

Stagger related elements by 40-80ms. Avoid animating everything.

### 5. Typography animation

- Reveal by line or word, not by character (char is for short words).
- Keep readable text static long enough.
- Align to a baseline grid; animate position, not font size (causes reflow).
- Never animate more than 3 properties on one element.

### 6. Data animation

- Bars grow from zero, values count with easing.
- Label first or with, not after.
- Use a fixed axis or mark it clearly when it changes.
- One highlight colour for the key number.

### 7. Sound pairing

Whooshes on transitions, ticks on numbers, impacts on reveals. Keep it light.

### 8. Render and QA

- Check frame by frame at transitions.
- Check at phone size.
- Check colour-blind safety (do not rely on red/green alone).
- Render at the target fps; avoid 24fps for UI-like graphics if 30/60 is expected.

## Expected outputs

- Storyboard.
- Style tokens (colours, type, motion).
- Key frames.
- Animated sequence in the chosen tool.
- Rendered masters per format.

## Quality checklist

- [ ] Static frames work without motion.
- [ ] One idea per scene.
- [ ] Text holds long enough to read.
- [ ] Easing consistent.
- [ ] Style tokens reused.
- [ ] Legible at phone size.
- [ ] Sound paired.
- [ ] No rasterised text.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Animating everything | chaotic | one hero motion per scene |
| Text too fast | unreadable | 1.5s+ hold |
| Off-brand | inconsistent | tokens |
| Animating font-size | jitter | animate scale/position |
| Data without labels | meaningless | label with the value |

## Verification requirements

- Frame-by-frame transition review.
- Read every text card at real size.
- Render all required formats.

## References

- Imported: `motion-design`, `remotion-motion-graphics`, `diagram-animation`,
  `motion-art-direction`, `motion-effects` (MIT upstreams).
- `youtube-video-producer`, `cinematic-trailer-editor`.
