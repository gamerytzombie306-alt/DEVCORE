---
name: cinematic-camera-director
description: Direct cinematic cameras for games, cinematics and animated films - shot language, lens choice, staging, camera moves, previs and gameplay-camera constraints. Use for trailers, cutscenes, machinima or in-game camera systems.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
  devcore/modes: [ANIMATION_STUDIO, VIDEO_PRODUCTION, ROBLOX_CINEMATICS]
---

# Cinematic Camera Director

A camera is a **narrator**. Every move must answer: what should the audience feel or notice now?

## When to use this skill

- Planning a trailer, cutscene or machinima shot list.
- A sequence feels flat and you cannot say why.
- Choosing lens, height and movement for a beat.
- In-game camera systems (follow, orbit, aim).
- Previs before animation.

## Required inputs

1. Script or beat sheet: what happens, what should the audience feel.
2. Characters, environment, and motion range.
3. Delivery: 16:9 cinematic, 9:16 shorts, in-game camera.
4. Engine constraints (Roblox camera API, Unity Cinemachine, Unreal Sequencer).
5. Budget: shots x complexity.

## Shot grammar

| Shot | Use | Notes |
| --- | --- | --- |
| Establishing wide | place + scale | hold long enough to read |
| Medium | character + action | default |
| Close-up | emotion | one face, one feeling |
| Insert | object/details | information beat |
| Over-the-shoulder | confrontation | keeps both faces |
| POV | immersion | use sparingly |
| Low angle | power | do not overuse |
| High angle | vulnerability | — |
| Dutch angle | unease | one per sequence max |

Cut on an action or an idea, never on a random frame. Match the eye-line.

## Workflow

### 1. Break the scene into beats

```
Beat 1 (0-6s): establish the heist crew waiting. feeling: tension.
Beat 2 (6-12s): the alarm. feeling: panic.
Beat 3 (12-20s): the chase. feeling: speed.
```

Each beat gets one shot idea, not five.

### 2. Choose lens and height per beat

```
wide   24-35mm  eye level   -> context
medium 50mm     chest      -> action
close  85-135mm eye        -> emotion
```

Longer lenses compress and isolate; wider lenses exaggerate space and speed.

### 3. Design the move

| Move | Effect | Watch |
| --- | --- | --- |
| Static | gravity, control | must compose well |
| Pan/tilt | reveal, follow | slow enough to read |
| Dolly in | intimacy, pressure | keep subject same size? |
| Dolly out | isolation, scale | — |
| Orbit | hero, product | background continuity |
| Crane up | scale, ending | smooth ease |
| Handheld | urgency | motivated, not default |
| Whip pan | transition | hide the cut |

Ease in and out. Linear camera motion looks robotic.

### 4. Compose the frame

- Rule of thirds / golden ratio for subjects.
- Headroom: not too much, not cropped.
- Leading lines toward the subject.
- Depth: foreground, subject, background (3 layers).
- Negative space for mood.
- Check the frame at 9:16 too if a short will be cut.

### 5. Plan cuts and transitions

- 180° rule; consistent screen direction.
- Cut on motion or look.
- Match cut for meaning.
- Fade/wipe only when the story calls for it.

### 6. Previs

Blockout with primitives and a camera; set timings; render a 480p pass. Approve timing before detail. Most cinematic problems are pacing problems.

### 7. Implement

- Blender: camera rig with target, timeline markers per shot.
- Unity: Cinemachine virtual cameras, timeline.
- Unreal: Sequencer shots + camera cuts.
- Roblox: `Camera.CameraType = Scriptable`, tween `CFrame` with `TweenService`,
  cutscene module with shot definitions.

### 8. Review

Watch muted (does the story read visually?), then with sound. Loop it 3 times. Cut the first shot if it is only setup.

## Expected outputs

- Beat sheet with intended feeling.
- Shot list: number, size, lens, height, move, duration, transition.
- Previs with timings.
- Final camera animation or implementation.
- Review notes.

## Quality checklist

- [ ] Each shot serves one beat.
- [ ] Screen direction consistent.
- [ ] Moves eased, motivated.
- [ ] Subject readable at thumbnail size.
- [ ] Cuts on action/idea.
- [ ] Both 16:9 and 9:16 framed if needed.
- [ ] Muted pass tells the story.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Constant movement | exhausting | static where possible |
| Lens soup | no coherence | pick a lens per sequence |
| Cutting on nothing | jarring | cut on motion |
| Too many shots | rushed | fewer, held longer |
| Ignoring safe area | subject cut on phones | frame for 9:16 |

## Verification requirements

- Previs approved before final animation.
- Muted viewing pass.
- Thumbnail test: is the subject clear at 160px?
- Check cuts frame by frame for pops.

## References

- Imported: `cinematic-previs`, `shot-composition` (VisualxIntelligence/motion-tools-and-skills, MIT).
- `animation-pipeline-engineer`, `cinematic-trailer-editor`, `roblox-machinima-director`.
