---
name: facial-animation-director
description: Direct facial animation and lip-sync for characters - shape keys, ARKit/viseme sets, phoneme timing, expression libraries, mocap cleanup and engine export. Use for dialogue, cinematics, avatars or VTuber-style rigs.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
  devcore/modes: [ANIMATION_STUDIO, BLENDER_3D]
---

# Facial Animation Director

Faces are read at a glance. The goal is **legible emotion at gameplay distance**, not anatomical perfection.

## When to use this skill

- A character speaks: lip-sync and expression.
- Building a shape-key library or ARKit-compatible face rig.
- Cleaning facial mocap.
- Exporting faces to Roblox, Unity, Unreal or web.
- Stylised characters whose faces are simple but expressive.

## Required inputs

1. Character mesh with face topology and shape keys (or a plan to add them).
2. Audio (dialogue) and language/pronunciation notes.
3. Target expression set: stylised 8-10, ARKit 52, or custom visemes.
4. Engine and export constraints.
5. Art direction: how exaggerated should expressions be?

## Shape-key standards

| Tier | Keys | Use |
| --- | --- | --- |
| Minimal | jawOpen, smile, frown, blink L/R, browUp/Down | mobile NPC |
| Stylised | + eyeSquint, browInner, mouthPucker, mouthWide, cheekPuff | hero character |
| ARKit | 52 blendshapes | face tracking / VTuber |
| Viseme | 10-15 mouth shapes | lip-sync |

Naming: `face_jawOpen`, `face_browInnerUp`, `viseme_AA`. One convention across characters.

## Workflow

### 1. Prepare the face rig

- Symmetric topology, edge loops around eyes and mouth.
- Shape keys created from the neutral, with `Basis` untouched.
- Every key tested alone and combined with its neighbours (keys drive each other).
- Corrective keys where combinations break (e.g. smile + wide).

### 2. Build the viseme set

Map phonemes to shapes:

```
AA/AH  -> mouth open wide      O/U  -> rounded
M/B/P  -> lips closed          F/V  -> teeth on lip
E/I    -> wide smile-ish      L    -> tongue tip
```

Use 10-15 shapes and co-articulate (blend between them with 1-3 frame overlap).

### 3. Lip-sync

Automated:
- Forced alignment (e.g. a phoneme aligner) → viseme timeline.
- Or Rhubarb Lip Sync (audio → mouth shapes) for stylised work.

Manual polish:
- Stressed syllables open wider.
- Close the mouth on pauses and before plosives.
- Offset the mouth ~1-2 frames after the audio for perceived sync.
- Silences must fully close, or the character looks possessed.

### 4. Expression layer

```
base emotion (2s+) -> secondary expression (blinks, micro) -> dialogue visemes
```

- Blink every 2-6 s, faster when stressed.
- Eyes lead the head: look before turning.
- Hold an expression for at least 6-8 frames to be read.
- Avoid the "dead-eyed stare": add constant micro movement.

### 5. Clean mocap

- Remove head jitter.
- Fix lip roll and eye crossing.
- Clamp jaw to anatomy.
- Bake at 24/30 fps, then hand-fix the 10 worst frames.

### 6. Export

| Target | Method |
| --- | --- |
| Blender/glTF | shape keys exported as morph targets |
| Unity | blendshapes on SkinnedMeshRenderer, Animator layers |
| Unreal | morph targets + facial animation curves |
| Roblox | Face texture / dynamic head if supported; document the limit |
| Web | THREE.MorphTargetInfluences |

Keep under the engine's morph-target limit (often 8 per mesh on mobile) - split the face into regions if needed.

### 7. Validate

- Watch at gameplay camera distance and on a phone-size screen.
- Check every viseme at 200% zoom.
- Check extremes: scream, laugh, disgust.
- Check audio sync with 5 random frames.

## Expected outputs

- Shape-key inventory and naming convention.
- Viseme map with co-articulation notes.
- Lip-sync timeline and polished curves.
- Expression library (poses) with hold timings.
- Export settings per engine.
- Validation notes.

## Quality checklist

- [ ] Symmetric topology; keys tested in combination.
- [ ] Viseme set documented and consistent.
- [ ] Mouth closed during silence.
- [ ] Blinks and micro-motion present.
- [ ] Expressions hold long enough to read.
- [ ] Morph-target budget respected.
- [ ] Sync checked frame by frame.
- [ ] Reads at gameplay distance.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| No corrective keys | face collapses on smile | combination keys |
| Too many morphs | engine drops them | region split or fewer keys |
| Perfect phoneme sync | feels off | offset 1-2 frames |
| Frozen eyes | uncanny | blinks + micro saccades |
| Ignoring distance | detailed but unreadable | exaggerate shape, not detail |

## Verification requirements

- Frame-by-frame sync check on 5 random points.
- Extreme-expression review.
- Engine import with all morphs present (count them).

## References

- Imported: `blender-facial-shapekeys` (EL4CTEO/blender-skills, MIT).
- `animation-pipeline-engineer`, `3d-character-art-director`, `motion-capture-pipeline`.
