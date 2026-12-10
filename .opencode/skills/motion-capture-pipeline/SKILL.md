---
name: motion-capture-pipeline
description: Capture, clean and retarget motion capture for games and animation - data formats, retargeting, foot contact, cleanup and export to Blender/Unity/Unreal/Roblox. Use when mocap data is noisy, feet slide, or a BVH/FBX clip must drive a rig.
license: MIT
compatibility: OpenCode, Claude Code, agent-skills
metadata:
  devcore/category: 3d-creative
  devcore/version: 1.0.0
  devcore/modes: [ANIMATION_STUDIO, BLENDER_3D]
---

# Motion Capture Pipeline

Raw mocap is never usable. The pipeline is **capture → clean → retarget → bake → validate**, and each stage has a measurable output.

## When to use this skill

- A BVH/FBX mocap clip must drive a game rig.
- Feet slide, hips pop, or the retarget looks wrong.
- Choosing between optical, inertial, video-based mocap or hand animation.
- Preparing Mixamo or custom captures for Roblox R15 or a custom rig.
- Combining mocap with keyframed animation.

## Required inputs

1. Source clip(s): format, frame rate, skeleton naming, units.
2. Target rig: bone names, rest pose, scale, engine.
3. Gameplay speeds (walk/run) so stride can be matched.
4. FPS target and clip length limits.
5. Licence for the mocap data (Mixamo terms differ from custom captures).

## Format notes

| Format | Contents | Use |
| --- | --- | --- |
| BVH | hierarchy + rotation channels | mocap interchange, Blender import |
| FBX | full scene, baked curves | Unity/Unreal/Blender |
| GLB | compact, glTF | web/three.js |
| C3D | optical marker data | raw capture processing |
| MP4 | video-based estimate | quick reference only |

## Workflow

### 1. Inspect and normalise

- Check frame rate (24/30/60), duration, units and up-axis.
- Rename bones to the target convention before retargeting.
- Trim lead-in/lead-out frames.
- Record source licence and clip name.

### 2. Clean the capture

- Remove jitter with a light smoothing filter, not heavy blur (it kills snaps).
- Fix marker swaps / flipping joints frame by frame.
- Ground the feet: identify contact frames and lock the lowest foot to the floor.
- Repair gaps by interpolation over short spans only.
- Keep a copy of the raw clip; cleanup is destructive.

### 3. Retarget

Blender:
```
Import FBX/BVH -> select armature -> target rig
Pose mode: select bones -> Constraints -> Copy Rotation (target bone)
Bake: Pose > Animation > Bake Action (visual keying, clear constraints)
```

Retarget mapping table:
```
source Hips      -> target Hips
source Spine1    -> target Spine
source LeftArm   -> target UpperArm.L
...
```

Check: hip height, arm length, leg length, foot orientation, scale.

### 4. Bake and clean up

- Bake to the target rig at the target FPS.
- Remove the source rig from the scene.
- Fix IK pops, knee/elbow hyperextension, and shoulder collapse with manual keys.
- Add root motion only if the game uses it (one policy, see `animation-pipeline-engineer`).

### 5. Match locomotion speed

```
speed = stride_distance / cycle_time
```
If the clip's implied speed is 3.1 m/s and the game runs at 4.0 m/s, either
scale clip speed (`4.0/3.1`) or adjust gameplay speed. Foot sliding > 5% of
stride is visible.

### 6. Loop and blend

- Make the first and last frame identical for loops.
- Trim to the loop point, not to an arbitrary frame count.
- Test blends between walk/run/idle: no hips pop, no foot cross.

### 7. Export

| Engine | Settings |
| --- | --- |
| Blender/glTF | bake animation, apply scale, Y-up |
| Unity | Humanoid if standard, else Generic; bake root transform per policy |
| Unreal | FBX, root motion mode, compression |
| Roblox | `Animation` asset per clip; R15 bone names; loop flag; priority |

### 8. Validate

- Record a video of the clip at gameplay camera.
- Check feet contact on the floor plane.
- Check no bone exceeds 90° twist.
- Compare to reference video side by side.
- Run all clips in the state machine together.

## Expected outputs

- Normalised clip library with source/licence metadata.
- Retarget mapping document.
- Baked, cleaned clips at target FPS.
- Foot-slide measurement and speed match.
- Validation video and notes.

## Quality checklist

- [ ] Source licence recorded.
- [ ] Frame rate/units normalised.
- [ ] Raw clip preserved.
- [ ] Retarget verified at extremes.
- [ ] Foot contact locked.
- [ ] Loop point correct.
- [ ] Root-motion policy consistent.
- [ ] Blends tested.

## Common failure modes

| Failure | Symptom | Fix |
| --- | --- | --- |
| Wrong up-axis | character lying down | convert before retarget |
| Over-smoothing | mushy motion | light filter, manual fixes |
| Ignoring stride | foot sliding | match speed |
| Mixed root motion | double movement | one policy |
| Bad loop point | hitch | identical first/last frame |
| No raw backup | cannot redo | keep source |

## Verification requirements

- Side-by-side reference vs. result.
- Numerical foot-slide check.
- Full state-machine run, not isolated clips.

## References

- Imported: `blender-animation`, `blender-character-rigging` (EL4CTEO/blender-skills, MIT).
- `animation-pipeline-engineer`, `facial-animation-director`.
